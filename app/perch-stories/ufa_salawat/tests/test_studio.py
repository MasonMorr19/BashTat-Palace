import http.client,json,os,shutil,sys,tempfile,threading,time,unittest
from pathlib import Path
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT);os.environ['STUDIO_PORT']='8799'
import studio
class Studio(unittest.TestCase):
    """Runs on a copy with a pretend builder, so the real level and the voice service are never touched."""
    def setUp(s):
        s.d=tempfile.mkdtemp();shutil.copy(os.path.join(ROOT,'level.json'),s.d);(Path(s.d)/'index.html').write_text('hi',encoding='utf-8');studio.HERE=s.d;s.built=[];studio.BUILD=lambda r:(s.built.append(r),{'rooms':r})[1]
        s.srv=studio.ThreadingHTTPServer(('127.0.0.1',8799),studio.H);threading.Thread(target=s.srv.serve_forever,daemon=True).start();s.first=studio.read()
    def tearDown(s):s.srv.shutdown();s.srv.server_close();shutil.rmtree(s.d)
    def call(s,path,body=None,token=True,host='127.0.0.1:8799',method=None):
        c=http.client.HTTPConnection('127.0.0.1',8799,timeout=5);h={'Host':host}
        if token:h['X-Studio']=studio.TOKEN
        c.request(method or ('POST' if body is not None else 'GET'),path,json.dumps(body) if body is not None else None,h);r=c.getresponse();d=r.read();c.close();return r.status,d
    def line(s):return studio.read()['rooms'][0]['lines']
    def test_edit_then_undo(s):
        i=next(i for i,x in enumerate(s.line()) if 'say' in x);self=s
        s.assertEqual(s.call('/api/save',{'room':'eagle','lines':{str(i):'  You are a   very quiet eagle. '}})[0],200);s.assertEqual(s.line()[i]['say'],'You are a very quiet eagle.');s.assertEqual(s.built,[['eagle']])
        s.assertEqual(s.call('/api/undo',{'x':1})[0],200);s.assertEqual(studio.read(),s.first);s.assertEqual(s.call('/api/undo',{'x':1})[0],400)
    def test_bashkort_words_are_locked(s):
        i=next(i for i,x in enumerate(s.line()) if 'word' in x);s.assertEqual(s.call('/api/save',{'room':'eagle','lines':{str(i):'something else'}})[0],400);s.assertEqual(studio.read(),s.first)
    def test_bad_input_changes_nothing(s):
        for b in({'room':'../x'},{'room':'eagle','ask':''},{'room':'eagle','ask':'x'*301},{'narrator':'nobody'},{'music':'../../x'},[1]):s.assertEqual(s.call('/api/save',b)[0],400,b)
        s.assertEqual(studio.read(),s.first)
    def test_failed_voice_keeps_the_old_version(s):
        def no(r):raise RuntimeError('The voice service is asleep.')
        studio.BUILD=no;c,d=s.call('/api/save',{'room':'eagle','ask':'A brand new question?'});s.assertEqual(c,500);s.assertIn('asleep',d.decode());s.assertEqual(studio.read(),s.first);s.assertEqual(studio.versions(),[])
    def put(s,name,data):
        p=Path(s.d)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    def get(s,name):return (Path(s.d)/name).read_bytes()
    def test_partial_build_restores_all_outputs(s):
        # These byte strings stand in for generated products; they contain no actual audio.
        old={'takes.json':b'old takes','story.js':b'old story','audio/andrew/eagle-world.mp3':b'old fixture, not audio','voices/en/old.mp3':b'old voice fixture, not audio','versions/level-1.json':json.dumps(s.first).encode(),'level.json':s.get('level.json')}
        for p,data in old.items():s.put(p,data)
        s.put('voices/ba/untouched.txt',b'source word metadata')
        def partial(r):
            s.put('takes.json',b'new partial takes');s.put('story.js',b'new partial story')
            s.put('audio/andrew/eagle-world.mp3',b'partial fixture, not audio')
            s.put('audio/andrew/new.mp3.part',b'new fixture, not audio');s.put('voices/en/new.mp3',b'new fixture, not audio')
            (Path(s.d)/'voices/en/old.mp3').unlink();s.put('story.js.part',b'partial')
            raise RuntimeError('Failure after writing outputs')
        studio.BUILD=partial
        status,data=s.call('/api/save',{'room':'eagle','ask':'A changed question?'})
        s.assertEqual(status,500);s.assertIn('Failure after',data.decode())
        for p,data in old.items():s.assertEqual(s.get(p),data,p)
        for p in ('audio/andrew/new.mp3.part','voices/en/new.mp3','story.js.part'):s.assertFalse((Path(s.d)/p).exists(),p)
        s.assertEqual(studio.versions(),['level-1.json'])
        s.assertEqual(s.get('voices/ba/untouched.txt'),b'source word metadata')
    def test_success_and_undo_keep_derived_products_in_step(s):
        def build(r):
            text=studio.read()['rooms'][0]['ask'].encode()
            s.put('takes.json',text);s.put('story.js',text);s.put('audio/andrew/eagle-world.mp3',text)
            return {'rooms':r}
        studio.BUILD=build;before=s.first['rooms'][0]['ask'].encode()
        build(['eagle'])
        s.assertEqual(s.call('/api/save',{'room':'eagle','ask':'A different question?'})[0],200)
        for p in ('takes.json','story.js','audio/andrew/eagle-world.mp3'):s.assertEqual(s.get(p),b'A different question?')
        s.assertEqual(len(studio.versions()),1)
        s.assertEqual(s.call('/api/undo',{'x':1})[0],200)
        s.assertEqual(studio.read(),s.first);s.assertEqual(studio.versions(),[])
        for p in ('takes.json','story.js','audio/andrew/eagle-world.mp3'):s.assertEqual(s.get(p),before)
    def test_failed_undo_restores_edited_revision_and_version(s):
        def build(r):
            s.put('takes.json',studio.read()['rooms'][0]['ask'].encode())
            return {'rooms':r}
        studio.BUILD=build
        s.assertEqual(s.call('/api/save',{'room':'eagle','ask':'A different question?'})[0],200)
        before=studio.read();take=s.get('takes.json');version=studio.versions();version_data=s.get('versions/'+version[0])
        def fail(r):
            s.put('takes.json',b'failed undo');raise RuntimeError('Undo build failed')
        studio.BUILD=fail;s.assertEqual(s.call('/api/undo',{'x':1})[0],500)
        s.assertEqual(studio.read(),before);s.assertEqual(s.get('takes.json'),take)
        s.assertEqual(studio.versions(),version);s.assertEqual(s.get('versions/'+version[0]),version_data)
    def test_reader_drains_before_writer_and_new_reads_get_busy(s):
        built=threading.Event();results=[];reader=studio.begin_read()
        s.assertTrue(reader)
        def build(r):built.set();return {'rooms':r}
        studio.BUILD=build
        writer=threading.Thread(target=lambda:results.append(s.call('/api/save',{'room':'eagle','ask':'A changed question?'})[0]))
        writer.start()
        try:
            until=time.monotonic()+3
            while not studio.LOCK.locked() and time.monotonic()<until:time.sleep(.01)
            s.assertTrue(studio.LOCK.locked());s.assertFalse(built.is_set())
            s.assertEqual(s.call('/api/level')[0],503)
        finally:
            studio.end_read();writer.join(5)
        s.assertFalse(writer.is_alive());s.assertTrue(built.is_set());s.assertEqual(results,[200])
    def test_get_and_head_cannot_see_partial_build(s):
        s.put('takes.json',b'old fixture');started=threading.Event();finish=threading.Event();results=[]
        def partial(r):
            s.put('takes.json',b'new partial');started.set()
            if not finish.wait(4):raise RuntimeError('Timed out in test')
            raise RuntimeError('Simulated later failure')
        studio.BUILD=partial
        writer=threading.Thread(target=lambda:results.append(s.call('/api/save',{'room':'eagle','ask':'A changed question?'})[0]))
        writer.start()
        try:
            s.assertTrue(started.wait(3))
            s.assertEqual(s.call('/api/level')[0],503)
            s.assertEqual(s.call('/takes.json')[0],503)
            s.assertEqual(s.call('/takes.json',method='HEAD')[0],503)
        finally:finish.set();writer.join(5)
        s.assertFalse(writer.is_alive());s.assertEqual(results,[500])
        s.assertEqual(s.call('/takes.json'),(200,b'old fixture'));s.assertEqual(studio.read(),s.first)
    def test_recovery_failure_keeps_snapshot_and_blocks_future_access(s):
        s.put('takes.json',b'old fixture');original=studio._restore
        def partial(r):
            s.put('takes.json',b'partial');raise RuntimeError('Synthetic build failure')
        def fail_restore(backup):raise OSError('Synthetic restore failure')
        studio.BUILD=partial;studio._restore=fail_restore
        try:
            status,data=s.call('/api/save',{'room':'eagle','ask':'A changed question?'})
            s.assertEqual(status,500);s.assertIn('Recovery required',data.decode())
            backup=Path(studio.RECOVERY_REQUIRED);s.assertEqual((backup/'takes.json').read_bytes(),b'old fixture')
            s.assertFalse(backup.is_relative_to(Path(s.d)))
            s.assertEqual(s.call('/api/level')[0],503)
            s.assertEqual(s.call('/api/save',{'room':'eagle','ask':'Another question?'})[0],503)
        finally:
            studio._restore=original
            if studio.RECOVERY_REQUIRED:
                backup=studio.RECOVERY_REQUIRED
                original(backup);shutil.rmtree(backup);studio.RECOVERY_REQUIRED=None
        s.assertEqual(s.get('takes.json'),b'old fixture')
    def test_redirected_output_is_refused_before_modification(s):
        target=Path(s.d)/'not-the-voices-folder';(target/'en').mkdir(parents=True)
        sentinel=target/'en'/'keep.txt';sentinel.write_bytes(b'do not touch')
        try:(Path(s.d)/'voices').symlink_to(target,target_is_directory=True)
        except OSError:s.skipTest('Creating a directory symlink requires permission here')
        status,data=s.call('/api/save',{'room':'eagle','ask':'A changed question?'})
        s.assertEqual(status,500);s.assertIn('redirected editor output',data.decode())
        s.assertEqual(sentinel.read_bytes(),b'do not touch');s.assertEqual(studio.read(),s.first)
        s.assertEqual(studio.versions(),[]);s.assertEqual(s.built,[])
    def test_other_websites_are_refused(s):
        s.assertEqual(s.call('/api/save',{'music':'none'},token=False)[0],403);s.assertEqual(s.call('/api/level',host='evil.example')[0],403);s.assertEqual(s.call('/api/save',{'music':'none'},host='evil.example')[0],403);s.assertEqual(studio.read(),s.first)
    def test_allowed_narrators_match_builder(s):
        # Read the constant definition, not make's import-time filesystem work.
        import ast
        tree=ast.parse((Path(ROOT)/'make.py').read_text(encoding='utf-8'))
        voices=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='VOICES' for t in n.targets))
        s.assertEqual(set(studio.NARRATORS),set(voices))
    def test_narrator_and_music(s):s.assertEqual(s.call('/api/save',{'narrator':'ava','music':'four-birds'})[0],200);s.assertEqual((studio.read()['narrator'],studio.read()['music']),('ava','four-birds'))
if __name__=='__main__':unittest.main()

import http.client,json,os,shutil,sys,tempfile,threading,unittest
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT);os.environ['STUDIO_PORT']='8799'
import studio
class Studio(unittest.TestCase):
    """Runs on a copy with a pretend builder, so the real level and the voice service are never touched."""
    def setUp(s):
        s.d=tempfile.mkdtemp();shutil.copy(os.path.join(ROOT,'level.json'),s.d);open(os.path.join(s.d,'index.html'),'w').write('hi');studio.HERE=s.d;s.built=[];studio.BUILD=lambda r:(s.built.append(r),{'rooms':r})[1]
        s.srv=studio.ThreadingHTTPServer(('127.0.0.1',8799),studio.H);threading.Thread(target=s.srv.serve_forever,daemon=True).start();s.first=studio.read()
    def tearDown(s):s.srv.shutdown();s.srv.server_close();shutil.rmtree(s.d)
    def call(s,path,body=None,token=True,host='127.0.0.1:8799'):
        c=http.client.HTTPConnection('127.0.0.1',8799);h={'Host':host}
        if token:h['X-Studio']=studio.TOKEN
        c.request('POST' if body is not None else 'GET',path,json.dumps(body) if body is not None else None,h);r=c.getresponse();d=r.read();c.close();return r.status,d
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
    def test_other_websites_are_refused(s):
        s.assertEqual(s.call('/api/save',{'music':'none'},token=False)[0],403);s.assertEqual(s.call('/api/level',host='evil.example')[0],403);s.assertEqual(s.call('/api/save',{'music':'none'},host='evil.example')[0],403);s.assertEqual(studio.read(),s.first)
    def test_narrator_and_music(s):s.assertEqual(s.call('/api/save',{'narrator':'ava','music':'four-birds'})[0],200);s.assertEqual((studio.read()['narrator'],studio.read()['music']),('ava','four-birds'))
if __name__=='__main__':unittest.main()

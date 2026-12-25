import unittest, tempfile, os
import app as module
class Tests(unittest.TestCase):
    def test_routes(self):
        with tempfile.TemporaryDirectory() as d:
            module.DB=os.path.join(d,'test.db')
            with module.app.test_client() as c:
                self.assertEqual(c.get('/').status_code,200)
                self.assertEqual(c.get('/api/history').json,[])
                self.assertEqual(c.post('/api/chat',json={}).status_code,400)
                self.assertEqual(c.delete('/api/history/test').status_code,200)
if __name__=='__main__': unittest.main()

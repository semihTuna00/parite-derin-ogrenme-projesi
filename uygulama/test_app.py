import unittest
from unittest.mock import patch
import app

class Tests(unittest.TestCase):
    def test_portable(self):
        self.assertTrue(app.PDF.read_bytes().startswith(b'%PDF'))
        self.assertEqual(len(app.ag.model['pages']),12)
    def test_neural(self):
        self.assertEqual(app.ag.predict('Pozisyon büyüklüğü')[0],52)
        self.assertEqual(app.ag.predict('Hareketli ortalamalar')[0],32)
    def test_off_topic(self):
        for q in ['Bugün hava nasıl?', 'Kedi nedir', 'Merhaba']:
            self.assertEqual(app.route(q),[])
    def test_archive(self):
        import json
        archive=json.loads((app.ROOT/'arsiv.json').read_text(encoding='utf8'))
        for item in archive['items']:
            self.assertIn(item['page'],app.notes)
            self.assertTrue(item['url'].startswith('https://tr.investing.com/news/'))
    def test_citation_validation(self):
        from unittest.mock import MagicMock
        import io
        with patch('app.KEY','test'),patch('app.urllib.request.urlopen') as send:
            send.return_value.__enter__.return_value=io.BytesIO(b'{"output":[{"content":[{"type":"output_text","text":"[P999]"}]}]}')
            with self.assertRaises(ValueError): app.generate('risk',[52],[])
    def test_pages(self):
        self.assertEqual(len(app.PAGES),189)
        for q,p,t in [('Fed faiz kararı',24,'Monetary Policy'),('risk yönetimi',52,'Position Sizing'),('korelasyon',38,'correlation'),('RSI',32,'RSI')]:
            self.assertIn(p,app.rank(q))
            self.assertIn(t,app.PAGES[p-1])
    def test_feed(self):
        def feed(date,host='tr.investing.com'):
            return app.parse(f'<rss><channel><item><title>Fed faiz kararı</title><link>https://{host}/news/test</link><pubDate>{date}</pubDate></item></channel></rss>')
        today=app.now().date()
        self.assertTrue(feed(today))
        from email.utils import format_datetime
        self.assertTrue(feed(format_datetime(app.now())))
        self.assertFalse(feed("unknown"))
        self.assertFalse(feed('2000-01-01'))
        self.assertFalse(feed(today,'example.org'))
    def test_outage(self):
        with patch('app.subprocess.check_output',side_effect=OSError()):
            app.refresh()
            self.assertEqual(len(app.bulletin()['errors']),2)
    def test_api_failure(self):
        with patch('app.KEY','test'),patch('app.urllib.request.urlopen',side_effect=OSError()):
            self.assertIn('Yerel',app.ask('risk yönetimi')['mode'])
    def test_unknown(self):
        self.assertFalse(app.ask('xyzxyz')['pages'])
    def test_search(self):
        self.assertTrue(app.retrieve('likidite'))
        self.assertIn('try',app.words('USDTRY'))

    def test_pairs(self):
        for pair,move in [('EUR/USD','gerileyebilir'),('USDTRY','yükselebilir')]:
            self.assertIn(move,app.analyze(app.norm('Fed faiz artırırsa '+pair)))
    def test_inflation(self):
        answer=app.analyze(app.norm('ABD TÜFE beklenti %3, gerçekleşen %3,4. Altın?'))
        self.assertIn('0,4 yüzde puan',answer)
        self.assertIn('ons altın baskı',answer)
    def test_jobs(self):
        answer=app.analyze(app.norm('ABD işsizlik beklentinin altında'))
        self.assertIn('dolar güç',answer)
        self.assertNotIn('ons altın',answer)
    def test_missing(self):
        result=app.analyze(app.norm('Kanada perakende satışları düştü'))
        self.assertIn('Kanada doları güç',result)
        self.assertIn('Kanada doları zayıf',result)
    def test_cut(self):
        self.assertIn('TL zayıf',app.analyze(app.norm('TCMB faiz indirimi beklenti 100 gerçekleşen 200')))
    def test_news(self):
        title='ABD enflasyonu beklentinin üzerinde'
        item=dict(title=title,page=26,comment=app.interpret(title,26))
        with patch('app.KEY',''),patch('app.bulletin',return_value=dict(items=[item])):
            result=app.ask('Bugünün haberlerini yorumla')['answer']
            self.assertIn('Olası etki [H1]',result)
            self.assertIn('dolar güç',result)

if __name__=='__main__': unittest.main()

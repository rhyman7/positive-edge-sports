import unittest
from preflight import inspect, utc


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.now = utc("2026-09-01T12:00Z")
        self.manifest = dict(season=2026,weeks=[dict(week=1,games=1,ids=["123"])])
        self.game = dict(id="123",week=1,start="2026-09-02T12:00Z",timeTbd=False,
                         away=dict(key="A",name="Alpha"),home=dict(key="B",name="Beta"))
        self.week = dict(season=2026,week=1,generatedAt="2026-09-01T11:00Z",weekGames=[self.game])

    def check(self):
        return inspect("CFB",self.manifest,self.week,self.now)

    def test_quality(self):
        self.assertEqual(self.check()["unresolved_pairings"],0)
        self.game["home"]["key"]=None
        self.game.update(timeTbd=True,start=None)
        self.week["generatedAt"]="2026-08-30T11:00Z"
        self.assertEqual(self.check(),dict(unresolved_pairings=1,events=1,unconfirmed=1,older_than_24h=True))

    def test_rejections(self):
        for key,value in [("season",2025),("week",2),("generatedAt","2026-10-01T00:00Z"),
                          ("generatedAt","2026-09-01"),("weekGames",[self.game]*2)]:
            with self.assertRaises(ValueError):
                inspect("CFB",self.manifest,{**self.week,key:value},self.now)
        self.game["id"]="124"
        with self.assertRaises(ValueError):
            self.check()

    def test_nfl(self):
        self.week["schedule"]=dict(week=1,games=[dict(id="2026_01_A_B",away="Alpha",
                                    home="Beta",start="2026-09-01T18:00-04:00")])
        self.assertEqual(inspect("NFL",self.manifest,self.week,self.now)["events"],1)

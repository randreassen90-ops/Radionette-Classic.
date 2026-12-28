import tempfile
import unittest
from pathlib import Path
from radionette.encoders import EncoderRouter
from radionette.smarthome import SimulatedHome
from radionette.model import Settings, MODES

class ExpansionTests(unittest.TestCase):
    def test_encoder_debounce_and_long_press(self):
        events=[]
        router=EncoderRouter(lambda action,delta:events.append((action,delta)), bindings={"1":{"rotate":"volume","short":"play_pause","long":"reset_bass"}},debounce_ms=35,long_ms=800)
        router.rotate(1,1)
        router.button_edge(1,True,0)
        router.button_edge(1,False,.01)
        router.button_edge(1,False,.10)
        router.button_edge(1,True,1)
        router.button_edge(1,False,2)
        self.assertEqual(events,[("volume",1),("play_pause",0),("reset_bass",0)])

    def test_simulated_home_network_and_camera_cleanup(self):
        home=SimulatedHome()
        self.assertTrue(home.command("camera","Inngang"))
        self.assertTrue(home.snapshot()["camera_active"])
        home.command("network",False)
        self.assertFalse(home.command("light","Stue"))
        home.command("leave_camera")
        self.assertFalse(home.snapshot()["camera_active"])
        home.command("network",True)
        self.assertTrue(home.command("light","Stue"))

    def test_old_settings_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Settings(Path(tmp)/"db.sqlite")
            store.db.execute("INSERT INTO settings VALUES (?, ?)",("volume","73"))
            store.db.execute("INSERT INTO settings VALUES (?, ?)",("future_unknown",'"keep"'))
            store.db.commit()
            data=store.load()
            self.assertEqual(data["volume"],73)
            store.save(data)
            self.assertEqual(store.db.execute("SELECT value FROM settings WHERE name='future_unknown'").fetchone()[0],'"keep"')
            self.assertEqual(MODES[:2],("Clock","Spectrum"))
            store.close()

if __name__=="__main__":
    unittest.main()

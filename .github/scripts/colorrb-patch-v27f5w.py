"""Add real Song/Pattern transport to the isolated F5W WebAssembly player."""
from pathlib import Path

path = Path("crates/orb-web-demo/src/lib.rs")
source = path.read_text(encoding="utf-8")

def replace_once(old, new):
    global source
    matches = source.count(old)
    if matches != 1:
        raise SystemExit(f"Expected one F5W transport anchor, got {matches}: {old}")
    source = source.replace(old, new, 1)

anchor = "    pub fn poll(&mut self) -> String {"
replace_once(anchor, r'''    /// Selects the sequencer's real playback mode before any new Play command.
    pub fn set_song_mode(&mut self, on: bool) -> Result<(), JsValue> {
        if self.player.snapshot().song_mode != on {
            self.player
                .send(Command::SongMode(on))
                .map_err(|_| JsValue::from_str("Playback mode command refused"))?;
        }
        Ok(())
    }

    /// The four pattern-mode selections stored in the RBS project, not song automation.
    pub fn pattern_selections(&self) -> Result<String, JsValue> {
        let song = self.song.as_ref().ok_or_else(|| JsValue::from_str("No song is loaded"))?;
        Ok(format!("{:?}", [
            song.tb303[0].params[1].min(31),
            song.tb303[1].params[1].min(31),
            song.tr808.params[1].min(31),
            song.tr909.params[1].min(31),
        ]))
    }

'''+anchor)
replace_once(r'"\"tempo\":{},\"generation\":{},\"unapplied\":{},\"latencyMs\":{},",',
             r'"\"songMode\":{},\"tempo\":{},\"generation\":{},\"unapplied\":{},\"latencyMs\":{},",')
replace_once('            s.playing,\n            s.tempo as f64 / 1000.0,',
             '            s.playing,\n            s.song_mode,\n            s.tempo as f64 / 1000.0,')
# Reflect the editable project when displaying the step being auditioned.
old = 'let song = self.visual_song.as_ref()?;'
if source.count(old) != 2:
    raise SystemExit("Expected the two F5W visual step methods")
source = source.replace(old, 'let song = self.song.as_ref()?;')
path.write_text(source, encoding="utf-8")

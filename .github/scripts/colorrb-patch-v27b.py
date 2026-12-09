from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1, a
 s=s.replace(a,b)
replace("    kit: Arc<SampleSet>,","    kit: Arc<SampleSet>,\n    visual_song: Option<orb_engine::song::Song>,")
replace("        tempo_sent: None,","        visual_song: None,\n        tempo_sent: None,")
replace("        self.send(Command::Load(e));","        self.send(Command::Load(e));\n        self.visual_song = Some(song);")
replace("    pub fn poll(&mut self) -> String {",'''    pub fn notes303(&mut self) -> String {
        let s = *self.player.snapshot();
        let mut notes = Vec::new();
        for k in 0..2 {
            let note = (|| {
                let song = self.visual_song.as_ref()?;
                if !s.playing || s.pending || s.gate_closed[k] { return None; }
                let live = s.live[k+1].as_slice();
                if *live.first()? == 0 { return None; }
                let pattern = song.tb303[k].patterns.get(s.patterns[k]? as usize)?;
                let index = *live.get(9)? as usize;
                if index >= pattern.length as usize { return None; }
                let n = pattern.steps.get(index)?;
                Some(format!("{{\\"step\\":{},\\"note\\":{},\\"up\\":{},\\"down\\":{},\\"accent\\":{},\\"slide\\":{},\\"rest\\":{}}}", index,n.note,n.up,n.down,n.accent,n.slide,n.rest))
            })();
            notes.push(note.unwrap_or_else(|| "null".into()));
        }
        format!("[{}]", notes.join(","))
    }

    pub fn poll(&mut self) -> String {''')
p.write_text(s)

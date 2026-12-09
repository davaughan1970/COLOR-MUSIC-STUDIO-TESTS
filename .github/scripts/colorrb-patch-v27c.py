from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, r'''    pub fn drums_live(&mut self) -> String {
        let s = *self.player.snapshot();
        let mut result = Vec::new();
        for k in 0..2 {
            let data = (|| {
                let song = self.visual_song.as_ref()?;
                if s.pending { return None; }
                let live = s.live[k+3].as_slice();
                let pat = s.patterns[k+2]? as usize;
                let pattern = if k == 0 { song.tr808.patterns.get(pat)? } else { song.tr909.patterns.get(pat)? };
                let step = *live.get(if k == 0 {29} else {30})?;
                let active = s.playing && !s.gate_closed[k+2] && *live.first()? != 0 && step < pattern.length;
                Some(format!("{{\"pattern\":{},\"step\":{},\"length\":{},\"active\":{},\"steps\":{:?}}}",pat,step,pattern.length,active,pattern.steps))
            })();
            result.push(data.unwrap_or_else(|| "null".into()));
        }
        format!("[{}]",result.join(","))
    }

'''+anchor)
p.write_text(s)

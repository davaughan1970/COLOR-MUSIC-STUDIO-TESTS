from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn effects_live(&mut self) -> String {
        use orb_engine::song::Device;
        let s = *self.player.snapshot();
        if s.pending || s.generation == 0 { return "[null,null,null,null]".into(); }
        let values: Vec<String> = [Device::Pcf, Device::Distortion, Device::Delay, Device::Compressor].iter().map(|d| {
            format!("{:?}", s.live[*d as usize].as_slice())
        }).collect();
        format!("[{}]", values.join(","))
    }

'''+anchor)
p.write_text(s)

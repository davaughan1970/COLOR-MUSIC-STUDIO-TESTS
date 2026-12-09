from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
s=s.replace('format!("[{}, {}, {}, {}]", s.mixer.pcf_id, s.mixer.comp_id, s.live[1].as_slice()[0], s.live[2].as_slice()[0])','format!("[{}, {}, {}, {}, {}, {}, {}]", s.mixer.pcf_id, s.mixer.comp_id, s.live[1].as_slice()[0], s.live[2].as_slice()[0], s.live[3].as_slice()[0], s.live[4].as_slice()[0], s.shuffle)')
s=s.replace('1 => Device::Tb303_2, _ => return Err(JsValue::from_str("Invalid machine"))','1 => Device::Tb303_2, 2 => Device::Tr808, 3 => Device::Tr909, _ => return Err(JsValue::from_str("Invalid machine"))')
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn set_shuffle_live(&mut self, value: u8) -> Result<(), JsValue> {
        self.player.send(Command::Shuffle(value.min(127))).map_err(|_| JsValue::from_str("Shuffle command refused"))?;
        Ok(())
    }

'''+anchor)
p.write_text(s)

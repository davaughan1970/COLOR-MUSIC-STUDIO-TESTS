from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn set_master_live(&mut self, value: u8) -> Result<(), JsValue> {
        self.player.send(Command::Master(value.min(127))).map_err(|_| JsValue::from_str("Master command refused"))?;
        Ok(())
    }

    pub fn set_mix_live(&mut self, channel: u8, field: u8, value: u8) -> Result<(), JsValue> {
        if channel > 3 || !(1..=4).contains(&field) { return Err(JsValue::from_str("Invalid mixer parameter")); }
        let value = value.min(if field == 4 { 1 } else { 127 });
        self.player.send(Command::MixerChannel { channel, field, value }).map_err(|_| JsValue::from_str("Mixer command refused"))?;
        Ok(())
    }

'''+anchor)
p.write_text(s)

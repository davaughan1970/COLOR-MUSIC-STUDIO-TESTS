from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn set_drum_param(&mut self, machine: u8, ctrl: u8, value: u8) -> Result<(), JsValue> {
        use orb_engine::song::Device;
        let device = match machine {
            0 => Device::Tr808,
            1 => Device::Tr909,
            _ => return Err(JsValue::from_str("Invalid drum machine")),
        };
        if ctrl < 2 || ctrl > if machine == 0 { 28 } else { 29 } { return Err(JsValue::from_str("Invalid drum parameter")); }
        let value = value.min(if machine == 0 && [11,14,17,19,21].contains(&ctrl) { 1 } else { 127 });
        self.player.send(Command::DeviceParam { device, ctrl, value })
            .map_err(|_| JsValue::from_str("Drum command refused"))?;
        Ok(())
    }

'''+anchor)
p.write_text(s)

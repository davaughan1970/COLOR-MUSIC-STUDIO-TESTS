from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn set_303_param(&mut self, machine: u8, ctrl: u8, value: u8) -> Result<(), JsValue> {
        use orb_engine::song::Device;
        let device = match machine {
            0 => Device::Tb303_1,
            1 => Device::Tb303_2,
            _ => return Err(JsValue::from_str("Invalid TB-303")),
        };
        if !(2..=8).contains(&ctrl) { return Err(JsValue::from_str("Invalid TB-303 parameter")); }
        let value = value.min(if ctrl == 8 { 1 } else { 127 });
        self.player.send(Command::DeviceParam { device, ctrl, value })
            .map_err(|_| JsValue::from_str("TB-303 command refused"))?;
        Ok(())
    }

'''+anchor)
p.write_text(s)

from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn routing_live(&mut self) -> String {
        let s = *self.player.snapshot();
        if s.pending || s.generation == 0 { return "null".into(); }
        format!("[{}, {}, {}, {}]", s.mixer.pcf_id, s.mixer.comp_id, s.live[1].as_slice()[0], s.live[2].as_slice()[0])
    }
    pub fn set_power_live(&mut self, machine: u8, value: u8) -> Result<(), JsValue> {
        use orb_engine::song::Device;
        let device = match machine { 0 => Device::Tb303_1, 1 => Device::Tb303_2, _ => return Err(JsValue::from_str("Invalid machine")) };
        self.player.send(Command::DeviceParam { device, ctrl: 0, value: value.min(1) }).map_err(|_| JsValue::from_str("Power command refused"))?;
        Ok(())
    }
    pub fn set_route_live(&mut self, id: u8, value: u8) -> Result<(), JsValue> {
        if ![1,2].contains(&id) || value > (if id == 1 { 5 } else { 4 }) { return Err(JsValue::from_str("Invalid routing")); }
        self.player.send(Command::MixerGlobal { id, value }).map_err(|_| JsValue::from_str("Routing command refused"))?;
        Ok(())
    }

'''+anchor)
p.write_text(s)

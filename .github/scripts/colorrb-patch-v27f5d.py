from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn set_fx_enabled(&mut self, effect: u8, value: u8) -> Result<(), JsValue> {
        use orb_engine::song::Device;
        let device = match effect { 0 => Device::Pcf, 1 => Device::Distortion, 2 => Device::Delay, 3 => Device::Compressor, _ => return Err(JsValue::from_str("Invalid effect")) };
        self.player.send(Command::DeviceParam { device, ctrl: 0, value: value.min(1) }).map_err(|_| JsValue::from_str("Effect command refused"))?;
        Ok(())
    }

'''+anchor)
p.write_text(s)

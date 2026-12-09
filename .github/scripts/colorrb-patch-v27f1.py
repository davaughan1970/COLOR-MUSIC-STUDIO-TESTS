from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn set_cutoff(&mut self, machine: u8, value: u8) -> Result<(), JsValue> {
        use orb_engine::song::Device;
        let device = match machine {
            0 => Device::Tb303_1,
            1 => Device::Tb303_2,
            _ => return Err(JsValue::from_str("Invalid TB-303")),
        };
        self.player.send(Command::DeviceParam { device, ctrl: 3, value: value.min(127) })
            .map_err(|_| JsValue::from_str("Cutoff command refused"))?;
        Ok(())
    }

'''+anchor)
p.write_text(s)

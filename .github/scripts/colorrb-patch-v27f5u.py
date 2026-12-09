from pathlib import Path

path = Path("crates/orb-web-demo/src/lib.rs")
source = path.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label}, found {count}")
    source = source.replace(old, new, 1)

replace_once(
    "    errors: Vec<String>,\n}",
    "    errors: Vec<String>,\n    song: Option<rbs::Song>,\n}",
    "Demo errors field",
)
replace_once(
    "        errors: Vec::new(),\n    })",
    "        errors: Vec::new(),\n        song: None,\n    })",
    "Demo initialization",
)
replace_once(
    "        self.send(Command::Load(e));\n        self.visual_song = Some(song);\n        Ok(())",
    "        self.send(Command::Load(e));\n        self.visual_song = Some(song);\n        self.song = Some(parsed);\n        Ok(())",
    "song load completion",
)

anchor = "    pub fn poll(&mut self) -> String {"
if source.count(anchor) != 1:
    raise SystemExit("Expected one Demo::poll method")
methods = r"""
    fn pattern_device(id: u8) -> Result<orb_engine::song::Device, JsValue> {
        use orb_engine::song::Device;
        match id {
            0 => Ok(Device::Tb303_1),
            1 => Ok(Device::Tb303_2),
            2 => Ok(Device::Tr808),
            3 => Ok(Device::Tr909),
            _ => Err(JsValue::from_str("Invalid pattern device")),
        }
    }

    /// Selects one of the 32 patterns on a ReBirth device.
    pub fn select_pattern(&mut self, device: u8, pattern: u8) -> Result<(), JsValue> {
        if pattern >= 32 {
            return Err(JsValue::from_str("Pattern must be 0–31"));
        }
        self.player
            .send(Command::DeviceParam {
                device: Self::pattern_device(device)?,
                ctrl: 1,
                value: pattern,
            })
            .map_err(|_| JsValue::from_str("Pattern selection refused"))?;
        let song = self.song.as_mut().ok_or_else(|| JsValue::from_str("No song is loaded"))?;
        match device {
            0 | 1 => song.tb303[device as usize].params[1] = pattern,
            2 => song.tr808.params[1] = pattern,
            3 => song.tr909.params[1] = pattern,
            _ => unreachable!(),
        }
        Ok(())
    }

    /// Returns the selected pattern's header and 16 steps as JSON.
    pub fn pattern_state(&self, device: u8, pattern: u8) -> Result<String, JsValue> {
        if pattern >= 32 {
            return Err(JsValue::from_str("Pattern must be 0–31"));
        }
        let song = self.song.as_ref().ok_or_else(|| JsValue::from_str("No song is loaded"))?;
        let (shuffle, length, steps) = match device {
            0 | 1 => {
                let pat = song.tb303[device as usize]
                    .patterns
                    .get(pattern as usize)
                    .ok_or_else(|| JsValue::from_str("Pattern is unavailable"))?;
                let steps = pat.steps.iter().map(|step| {
                    format!("[{},{},{},{},{},{}]", step.note, step.slide, step.accent, step.up, step.down, step.rest)
                }).collect::<Vec<_>>().join(",");
                (pat.shuffle, pat.length, steps)
            }
            2 => {
                let pat = song.tr808.patterns.get(pattern as usize)
                    .ok_or_else(|| JsValue::from_str("Pattern is unavailable"))?;
                let steps = pat.steps.iter().map(|step| {
                    format!("[{}]", step.iter().map(u8::to_string).collect::<Vec<_>>().join(","))
                }).collect::<Vec<_>>().join(",");
                (pat.shuffle, pat.length, steps)
            }
            3 => {
                let pat = song.tr909.patterns.get(pattern as usize)
                    .ok_or_else(|| JsValue::from_str("Pattern is unavailable"))?;
                let steps = pat.steps.iter().map(|step| {
                    format!("[{}]", step.iter().map(u8::to_string).collect::<Vec<_>>().join(","))
                }).collect::<Vec<_>>().join(",");
                (pat.shuffle, pat.length, steps)
            }
            _ => return Err(JsValue::from_str("Invalid pattern device")),
        };
        Ok(format!(
            "{{\"device\":{},\"pattern\":{},\"shuffle\":{},\"length\":{},\"steps\":[{}]}}",
            device, pattern, shuffle, length, steps
        ))
    }

    /// Edits one field in a pattern step and keeps the loaded RBS model in sync for saving.
    pub fn set_step_field(
        &mut self,
        device: u8,
        pattern: u8,
        step: u8,
        field: u8,
        value: u8,
    ) -> Result<(), JsValue> {
        if pattern >= 32 || step >= 16 {
            return Err(JsValue::from_str("Pattern or step is out of range"));
        }
        let dev = Self::pattern_device(device)?;
        self.player
            .send(Command::StepField { device: dev, pattern, step, field, value })
            .map_err(|_| JsValue::from_str("Pattern step edit refused"))?;
        let song = self.song.as_mut().ok_or_else(|| JsValue::from_str("No song is loaded"))?;
        match device {
            0 | 1 if field <= 5 => {
                let target = &mut song.tb303[device as usize].patterns[pattern as usize].steps[step as usize];
                match field {
                    0 => target.note = value.min(12),
                    1 => target.slide = value.min(1),
                    2 => target.accent = value.min(1),
                    3 => target.up = value.min(1),
                    4 => target.down = value.min(1),
                    5 => target.rest = value.min(1),
                    _ => unreachable!(),
                }
            }
            2 if field < 12 => song.tr808.patterns[pattern as usize].steps[step as usize][field as usize] = value.min(1),
            3 if field < 12 => song.tr909.patterns[pattern as usize].steps[step as usize][field as usize] = value.min(3),
            0 | 1 => return Err(JsValue::from_str("Invalid TB-303 step field")),
            _ => return Err(JsValue::from_str("Invalid drum step field")),
        }
        Ok(())
    }

    /// Edits a pattern's shuffle or step-count header and keeps the RBS model in sync.
    pub fn set_pattern_field(
        &mut self,
        device: u8,
        pattern: u8,
        field: u8,
        value: u8,
    ) -> Result<(), JsValue> {
        if pattern >= 32 || field > 1 {
            return Err(JsValue::from_str("Pattern header is out of range"));
        }
        let dev = Self::pattern_device(device)?;
        self.player
            .send(Command::PatternField { device: dev, pattern, field, value })
            .map_err(|_| JsValue::from_str("Pattern header edit refused"))?;
        let song = self.song.as_mut().ok_or_else(|| JsValue::from_str("No song is loaded"))?;
        let (shuffle, length) = match device {
            0 | 1 => {
                let p = &mut song.tb303[device as usize].patterns[pattern as usize];
                (&mut p.shuffle, &mut p.length)
            }
            2 => {
                let p = &mut song.tr808.patterns[pattern as usize];
                (&mut p.shuffle, &mut p.length)
            }
            3 => {
                let p = &mut song.tr909.patterns[pattern as usize];
                (&mut p.shuffle, &mut p.length)
            }
            _ => return Err(JsValue::from_str("Invalid pattern device")),
        };
        if field == 0 { *shuffle = value.min(127); }
        else { *length = value.clamp(1, 16); }
        Ok(())
    }

    /// Exports the edited song as an RBS file.
    pub fn export_song(&self) -> Result<Vec<u8>, JsValue> {
        self.song.as_ref()
            .ok_or_else(|| JsValue::from_str("No song is loaded"))?
            .write()
            .map_err(err)
    }

"""
source = source.replace(anchor, methods + anchor, 1)
path.write_text(source, encoding="utf-8")

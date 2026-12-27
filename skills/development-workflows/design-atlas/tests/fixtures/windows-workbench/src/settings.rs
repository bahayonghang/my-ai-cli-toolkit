#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Material {
    Mica,
    Airy,
    Solid,
    Black,
}

#[derive(Default)]
pub struct Settings {
    pub airy: bool,
    pub reduce: bool,
    pub oled: bool,
}

impl Settings {
    pub fn material(&self, effects: bool) -> Material {
        if self.oled {
            Material::Black
        } else if !effects || self.reduce {
            Material::Solid
        } else if self.airy {
            Material::Airy
        } else {
            Material::Mica
        }
    }
}

#[test]
fn restoring_effects_keeps_the_requested_material() {
    let mut state = Settings::default();
    assert_eq!(state.material(true), Material::Mica);
    state.airy = true;
    assert_eq!(state.material(true), Material::Airy);
    state.reduce = true;
    assert_eq!(state.material(true), Material::Solid);
    state.oled = true;
    assert_eq!(state.material(true), Material::Black);
    state.reduce = false;
    assert_eq!(state.material(true), Material::Black);
    state.oled = false;
    assert_eq!(state.material(true), Material::Airy);
    state.airy = false;
    assert_eq!(state.material(false), Material::Solid);
}

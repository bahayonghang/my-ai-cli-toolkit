// Read-only host preferences. DWM operations target this fixture window alone.
use gpui::{Window, WindowBackgroundAppearance};
use raw_window_handle::{HasWindowHandle, RawWindowHandle};
use windows::{
    UI::ViewManagement::UISettings,
    Wdk::System::SystemServices::RtlGetVersion,
    Win32::{
        Foundation::HWND,
        Graphics::Dwm::*,
        System::SystemInformation::OSVERSIONINFOW,
        UI::{
            Accessibility::{HCF_HIGHCONTRASTON, HIGHCONTRASTW},
            WindowsAndMessaging::{IsWindowVisible, SPI_GETHIGHCONTRAST, SystemParametersInfoW},
        },
    },
};

use crate::settings::{Material, Settings};

pub fn hwnd(window: &Window) -> Option<HWND> {
    let RawWindowHandle::Win32(handle) = HasWindowHandle::window_handle(window).ok()?.as_raw()
    else {
        return None;
    };
    Some(HWND(handle.hwnd.get() as *mut _))
}

pub fn visible(window: &Window) -> bool {
    unsafe { IsWindowVisible(hwnd(window).expect("own window")).as_bool() }
}

pub fn backdrop(window: &Window) -> Option<i32> {
    attribute(window, DWMWA_SYSTEMBACKDROP_TYPE)
}

pub fn dark(window: &Window) -> Option<i32> {
    attribute(window, DWMWA_USE_IMMERSIVE_DARK_MODE)
}

fn attribute(window: &Window, name: DWMWINDOWATTRIBUTE) -> Option<i32> {
    let mut value = 0_i32;
    unsafe {
        DwmGetWindowAttribute(
            hwnd(window)?,
            name,
            (&raw mut value).cast(),
            size_of_val(&value) as u32,
        )
        .ok()?;
    }
    Some(value)
}

pub fn effects() -> bool {
    let mut contrast = HIGHCONTRASTW {
        cbSize: size_of::<HIGHCONTRASTW>() as u32,
        ..Default::default()
    };
    let result = unsafe {
        SystemParametersInfoW(
            SPI_GETHIGHCONTRAST,
            contrast.cbSize,
            Some((&raw mut contrast).cast()),
            Default::default(),
        )
    };
    result.is_ok()
        && !contrast.dwFlags.contains(HCF_HIGHCONTRASTON)
        && UISettings::new()
            .and_then(|s| s.AdvancedEffectsEnabled())
            .unwrap_or(false)
}

fn supports_mica() -> bool {
    let mut version = OSVERSIONINFOW {
        dwOSVersionInfoSize: size_of::<OSVERSIONINFOW>() as u32,
        ..Default::default()
    };
    unsafe {
        RtlGetVersion(&mut version).is_ok()
            && version.dwBuildNumber >= 22621
            && DwmIsCompositionEnabled().is_ok_and(|v| v.as_bool())
    }
}

pub fn apply(settings: &Settings, previous: Option<Material>, window: &Window) -> Material {
    let dark = i32::from(settings.oled);
    let mode_ok = unsafe {
        DwmSetWindowAttribute(
            hwnd(window).expect("own window"),
            DWMWA_USE_IMMERSIVE_DARK_MODE,
            (&raw const dark).cast(),
            size_of_val(&dark) as u32,
        )
        .is_ok()
    };
    let mut material = settings.material(effects());
    if material == Material::Mica {
        if mode_ok && supports_mica() {
            if previous != Some(Material::Mica) {
                window.set_background_appearance(WindowBackgroundAppearance::MicaBackdrop);
            }
            if backdrop(window) == Some(DWMSBT_MAINWINDOW.0) {
                return material;
            }
        }
        material = Material::Solid;
    }
    // Even when DWM reports 2 after a toggle, fill *all* client pixels.
    if previous != Some(material) {
        window.set_background_appearance(WindowBackgroundAppearance::Opaque);
    }
    material
}

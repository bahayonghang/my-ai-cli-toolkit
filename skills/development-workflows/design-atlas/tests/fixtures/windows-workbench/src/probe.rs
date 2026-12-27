use super::*;
use windows::Win32::{
    Foundation::{HWND, RECT},
    UI::WindowsAndMessaging::*,
};

// GPUI defers placement while hidden. Size this test HWND without displaying it.
// Work between GPUI updates because WM_SIZE can call back into the app.
pub fn size_hidden(hwnd: HWND, scale: f32) {
    let width = (880. * scale).round() as i32;
    let height = (600. * scale).round() as i32;
    let mut client = RECT::default();
    let mut outer = RECT::default();
    unsafe {
        assert!(!IsWindowVisible(hwnd).as_bool());
        GetClientRect(hwnd, &mut client).unwrap();
        GetWindowRect(hwnd, &mut outer).unwrap();
        let border = outer.right - outer.left - client.right;
        let caption = outer.bottom - outer.top - client.bottom;
        SetWindowPos(
            hwnd,
            None,
            0,
            0,
            width + border,
            height + caption,
            SWP_NOACTIVATE | SWP_NOZORDER,
        )
        .unwrap();
        GetClientRect(hwnd, &mut client).unwrap();
        println!("physical client={}x{}", client.right, client.bottom);
    }
}

// Exercise the same installed keyboard handlers as the interactive window.
// These are GPUI events, not physical input or foreground pixel evidence.
pub fn replay(handle: WindowHandle<Workbench>, cx: &mut App) {
    let entity = handle.entity(cx).unwrap();
    cx.update_window(handle.into(), |_, window, cx| {
        window.bounds_changed(cx);
        window.draw(cx).clear(cx);
    })
    .unwrap();
    let mut step = |keys: &[&'static str], expected_focus: usize| {
        for key in keys {
            cx.update_window(handle.into(), |_, window, cx| {
                let keystroke = Keystroke::parse(key).unwrap();
                window.dispatch_keystroke(keystroke.clone(), cx);
                window.dispatch_event(PlatformInput::KeyUp(KeyUpEvent { keystroke }), cx);
                window.draw(cx).clear(cx);
            })
            .unwrap();
        }
        cx.update_window(handle.into(), |_, window, cx| {
            let view = entity.read(cx);
            let focus = view
                .focus
                .iter()
                .position(|handle| handle.is_focused(window));
            assert_eq!(focus, Some(expected_focus), "focus after {keys:?}");
            let width = view.rail_width.get();
            let selected = view.selected;
            let surface = view.material;
            let dense = view.dense;
            let dwm = host::backdrop(window);
            let dark = host::dark(window);
            assert!(!host::visible(window));
            if keys.is_empty() {
                println!(
                    "viewport={:?} scale={}",
                    window.viewport_size(),
                    window.scale_factor()
                );
            }
            assert!(
                window.viewport_size().width > px(790.) && window.viewport_size().height > px(550.)
            );
            assert_eq!(dark, Some(view.settings.oled.into()));
            println!(
                "{keys:?} focus={expected_focus} rail={width:?} selected={selected} \
                material={surface:?} dense={dense} DWM={dwm:?} dark={dark:?}"
            );
            (width, selected, surface, dense)
        })
        .unwrap()
    };
    let (expanded, _, normal, _) = step(&[], TOGGLE);
    assert_eq!(
        normal,
        Material::Mica,
        "requires a Mica-capable environment"
    );
    assert_eq!(step(&["tab", "tab", "enter"], 2).1, 2);
    let (collapsed, selected, _, _) = step(&["escape"], TOGGLE);
    assert!(collapsed < expanded);
    assert_eq!(selected, 2);
    assert_eq!(step(&["enter"], TOGGLE), (expanded, 2, normal, false));
    assert_eq!(
        step(&["tab", "tab", "tab", "tab", "tab", "tab", "enter"], REDUCE).2,
        Material::Solid
    );
    assert_eq!(step(&["enter"], REDUCE).2, Material::Mica);
    assert_eq!(
        step(&["shift-tab", "shift-tab", "enter"], AIRY).2,
        Material::Airy
    );
    assert!(step(&["tab", "enter"], WASH).3);
    assert_eq!(step(&["tab", "enter"], REDUCE).2, Material::Solid);
    step(&["shift-tab"], 3);
    assert_eq!(step(&["tab", "tab", "enter"], OLED).2, Material::Black);
    assert_eq!(step(&["shift-tab", "enter"], REDUCE).2, Material::Black);
    assert_eq!(
        step(&["tab", "enter"], OLED),
        (expanded, 2, Material::Airy, true)
    );
    assert!(!step(&["shift-tab", "shift-tab", "enter"], WASH).3);
    assert_eq!(step(&["shift-tab", "enter"], AIRY).2, normal);
    // Fixed viewport, points inside Samples and the sidebar trigger.
    for (x, y, expected_width) in [
        (80., 120., expanded),
        (48., 72., collapsed),
        (48., 72., expanded),
    ] {
        cx.update_window(handle.into(), |_, window, cx| {
            let position = point(px(x), px(y));
            let button = MouseButton::Left;
            let modifiers = Modifiers::default();
            window.dispatch_event(
                PlatformInput::MouseMove(MouseMoveEvent {
                    position,
                    pressed_button: None,
                    modifiers,
                }),
                cx,
            );
            window.dispatch_event(
                PlatformInput::MouseDown(MouseDownEvent {
                    button,
                    position,
                    modifiers,
                    click_count: 1,
                    first_mouse: false,
                }),
                cx,
            );
            window.dispatch_event(
                PlatformInput::MouseUp(MouseUpEvent {
                    button,
                    position,
                    modifiers,
                    click_count: 1,
                }),
                cx,
            );
            window.draw(cx).clear(cx);
            let view = entity.read(cx);
            assert_eq!(view.selected, 1);
            assert_eq!(view.rail_width.get(), expected_width);
            assert!(!host::visible(window));
            println!("pointer=({x},{y}) selected=1 rail={expected_width:?}");
        })
        .unwrap();
    }
    println!("PASS hidden GPUI event and layout replay");
}

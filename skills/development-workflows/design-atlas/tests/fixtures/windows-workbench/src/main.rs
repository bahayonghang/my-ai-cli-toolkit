mod host;
mod probe;
mod settings;

use gpui::{prelude::*, *};
use settings::{Material, Settings};
use std::{cell::Cell, rc::Rc};

const TOGGLE: usize = 0;
const ITEMS: [&str; 3] = ["Samples", "Reviews", "Archive"];
const AIRY: usize = 4;
const WASH: usize = 5;
const REDUCE: usize = 6;
const OLED: usize = 7;

struct Workbench {
    settings: Settings,
    material: Material,
    focus: [FocusHandle; 8],
    dense: bool,
    expanded: bool,
    selected: usize,
    rail_width: Rc<Cell<Pixels>>,
}

impl Workbench {
    fn sync(&mut self, window: &mut Window, cx: &mut Context<Self>) {
        self.material = host::apply(&self.settings, Some(self.material), window);
        cx.notify();
    }

    fn activate(&mut self, id: usize, window: &mut Window, cx: &mut Context<Self>) {
        match id {
            TOGGLE => self.expanded = !self.expanded,
            AIRY if !self.locked(id) => self.settings.airy ^= true,
            WASH if !self.locked(id) => self.dense ^= true,
            REDUCE => self.settings.reduce ^= true,
            OLED => self.settings.oled ^= true,
            1..=3 => self.selected = id,
            _ => return,
        }
        self.sync(window, cx);
        window.focus(&self.focus[id], cx);
    }

    fn locked(&self, id: usize) -> bool {
        match id {
            AIRY => self.settings.reduce || self.settings.oled || !host::effects(),
            WASH => !matches!(self.material, Material::Mica | Material::Airy),
            _ => false,
        }
    }

    fn button(&self, id: usize, label: String, cx: &mut Context<Self>) -> AnyElement {
        let locked = self.locked(id);
        let black = self.settings.oled;
        let row = div()
            .flex()
            .items_center()
            .h(px(40.))
            .px_2()
            .rounded_md()
            .border_2()
            .border_color(transparent_black())
            .bg(rgb(match (black, id == self.selected) {
                (true, true) => 0x174373,
                (true, false) => 0x161616,
                (false, true) => 0xbdd9ff,
                (false, false) => 0xf5f8fb,
            }));
        if locked {
            return row
                .child(format!("{label}  (unavailable)"))
                .into_any_element();
        }
        row.id(("control", id))
            .track_focus(&self.focus[id])
            .aria_label(label.clone())
            .role(Role::Button)
            .accessibility_id(format!("control-{id}"))
            .cursor_pointer()
            .focus(move |row| row.border_color(rgb(if black { 0x9cd2ff } else { 0x064fc7 })))
            .on_click(cx.listener(move |this, _, window, cx| this.activate(id, window, cx)))
            .child(label)
            .into_any_element()
    }
}

impl Render for Workbench {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let width = self.rail_width.clone();
        let ground = match self.material {
            Material::Mica => solid_background(transparent_black()),
            Material::Airy => linear_gradient(
                118.,
                linear_color_stop(rgb(0x99c9ff), 0.),
                linear_color_stop(rgb(0xeebbe7), 1.),
            ),
            Material::Black => solid_background(rgb(0)),
            Material::Solid => solid_background(rgb(0xf3f3f3)),
        };
        let wash = match self.material {
            Material::Airy | Material::Mica => {
                rgba(if self.dense { 0xf8fbfff5 } else { 0xf8fbffe6 })
            }
            Material::Black => rgb(0),
            Material::Solid => rgb(0xf8fbff),
        };
        let mut rail = div()
            .flex()
            .flex_col()
            .gap_2()
            .p_3()
            .h_full()
            .flex_none()
            .w(px(if self.expanded { 204. } else { 80. }))
            .bg(wash)
            .child(
                self.button(
                    TOGGLE,
                    if self.expanded {
                        "Hide sidebar"
                    } else {
                        "Menu"
                    }
                    .into(),
                    cx,
                ),
            );
        if self.expanded {
            for (index, name) in ITEMS.iter().enumerate() {
                rail = rail.child(self.button(index + 1, name.to_string(), cx));
            }
            rail = rail.child(div().flex_1()).child("Local sample");
        }
        let detail = div()
            .flex()
            .flex_col()
            .p_5()
            .gap_3()
            .flex_1()
            .bg(wash)
            .child(div().text_2xl().child(ITEMS[self.selected - 1]))
            .child("Record 042  /  Coastal survey")
            .child(format!(
                "Request  {}     Applied  {:?}",
                if self.settings.airy { "Airy" } else { "System" },
                self.material
            ))
            .child(
                self.button(
                    AIRY,
                    if self.settings.airy {
                        "Use System Backdrop"
                    } else {
                        "Use Synthesized Glass"
                    }
                    .into(),
                    cx,
                ),
            )
            .child(self.button(
                WASH,
                format!("Advanced · Stronger wash    {}", self.dense),
                cx,
            ))
            .child(self.button(
                REDUCE,
                format!("Reduce transparency    {}", self.settings.reduce),
                cx,
            ))
            .child(self.button(OLED, format!("OLED black    {}", self.settings.oled), cx))
            .child("HyperGlass unavailable · no compatible capture path")
            .child("Tab to move   /   Enter to select   /   Esc to collapse");
        div()
            .size_full()
            .bg(ground)
            .when(self.material == Material::Airy, |root| {
                root.child(
                    div()
                        .absolute()
                        .top(px(125.))
                        .left(px(152.))
                        .size(px(180.))
                        .rounded_full()
                        .shadow(vec![
                            BoxShadow::new(px(0.), px(0.), rgba(0xb4f9ffff).into())
                                .blur_radius(px(132.))
                                .spread_radius(px(80.)),
                        ]),
                )
            })
            .pt(px(40.))
            .px_4()
            .pb_4()
            .text_color(rgb(if self.settings.oled {
                0xffffff
            } else {
                0x152336
            }))
            .text_base()
            .on_key_down(cx.listener(|this, event: &KeyDownEvent, window, cx| {
                match event.keystroke.key.as_str() {
                    "tab" if event.keystroke.modifiers.shift => window.focus_prev(cx),
                    "tab" => window.focus_next(cx),
                    "escape" if this.expanded => this.activate(TOGGLE, window, cx),
                    _ => return,
                }
                cx.stop_propagation();
            }))
            .child(
                div()
                    .flex()
                    .gap_4()
                    .size_full()
                    .on_children_prepainted(move |bounds, _, _| width.set(bounds[0].size.width))
                    .child(rail)
                    .child(detail),
            )
    }
}

fn run(hidden: bool) {
    gpui_platform::application().run(move |cx| {
        let bounds = Bounds::centered(None, size(px(880.), px(600.)), cx);
        let opening = cx.open_window(
            WindowOptions {
                app_id: Some("atlas.workbench.205".into()),
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                window_min_size: Some(size(px(800.), px(560.))),
                focus: !hidden,
                show: !hidden,
                ..Default::default()
            },
            |window, cx| {
                window.set_window_title("Atlas · Material probe");
                cx.new(|cx| {
                    let settings = Settings::default();
                    let material = host::apply(&settings, None, window);
                    cx.observe_window_appearance(window, Workbench::sync)
                        .detach();
                    cx.observe_window_activation(window, Workbench::sync)
                        .detach();
                    let focus = std::array::from_fn(|_| cx.focus_handle().tab_stop(true));
                    window.focus(&focus[TOGGLE], cx);
                    Workbench {
                        settings,
                        material,
                        focus,
                        expanded: true,
                        dense: false,
                        selected: 1,
                        rail_width: Rc::default(),
                    }
                })
            },
        );
        cx.on_window_closed(|cx, _| cx.quit()).detach();
        cx.spawn(async move |cx| {
            let handle = opening.await.expect("open GPUI window");
            if hidden {
                let (hwnd, scale) = handle
                    .update(cx, |_, window, _| {
                        (host::hwnd(window).unwrap(), window.scale_factor())
                    })
                    .unwrap();
                probe::size_hidden(hwnd, scale);
                cx.update(|cx| {
                    probe::replay(handle, cx);
                    cx.quit();
                });
            }
        })
        .detach();
    });
}

fn main() {
    match std::env::args().nth(1).as_deref() {
        Some("--probe") => run(true),
        Some("--track-b") => run(false),
        _ => {
            eprintln!(
                "Use --probe on an isolated non-input desktop or --track-b on a dedicated interactive desktop."
            );
            std::process::exit(2);
        }
    }
}

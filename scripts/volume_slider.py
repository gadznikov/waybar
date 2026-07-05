#!/usr/bin/env python3
"""Draggable volume slider popup, anchored via layer-shell under the bar.
Click the volume module again to close it (toggle)."""

import gi
import os
import signal
import subprocess
import sys

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, GLib, Gtk, GtkLayerShell  # noqa: E402

SINK = "@DEFAULT_AUDIO_SINK@"


def get_volume():
    out = subprocess.run(
        ["wpctl", "get-volume", SINK], capture_output=True, text=True
    ).stdout
    return round(float(out.split()[1]) * 100)


def set_volume(percent):
    subprocess.Popen(["wpctl", "set-volume", SINK, f"{int(percent)}%"])
    subprocess.Popen(["pkill", "-RTMIN+8", "waybar"])


def close_other_instances():
    my_pid = os.getpid()
    out = subprocess.run(
        ["pgrep", "-f", "volume_slider.py"], capture_output=True, text=True
    ).stdout
    others = [int(p) for p in out.split() if p.strip() and int(p) != my_pid]
    if others:
        for pid in others:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        sys.exit(0)


close_other_instances()

win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
win.set_decorated(False)
win.set_resizable(False)
win.set_default_size(220, 46)

GtkLayerShell.init_for_window(win)
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.TOP, True)
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.RIGHT, True)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 30)
# Approximate horizontal offset to sit under the volume module (clock module
# is to its right). Tweak this if it doesn't line up on your screen width.
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.RIGHT, 170)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.ON_DEMAND)

css = b"""
window {
    background-color: rgba(21, 23, 29, 0.95);
    border: 1px solid #313244;
}
scale {
    margin: 12px 16px;
}
scale trough {
    background-color: #313244;
    border-radius: 4px;
    min-height: 6px;
}
scale highlight {
    background-color: #89b4fa;
    border-radius: 4px;
}
scale slider {
    background-color: #cdd6f4;
    border-radius: 50%;
    min-width: 14px;
    min-height: 14px;
    margin: -5px;
}
"""
provider = Gtk.CssProvider()
provider.load_from_data(css)
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
)

box = Gtk.Box()
scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
scale.set_draw_value(False)
scale.set_value(get_volume())
scale.set_hexpand(True)
scale.connect("value-changed", lambda s: set_volume(s.get_value()))
box.pack_start(scale, True, True, 0)
win.add(box)


def on_focus_out(_widget, _event):
    Gtk.main_quit()
    return False


def on_key(_widget, event):
    if event.keyval == Gdk.KEY_Escape:
        Gtk.main_quit()


win.connect("focus-out-event", on_focus_out)
win.connect("key-press-event", on_key)
win.connect("destroy", Gtk.main_quit)

win.show_all()
win.present()
Gtk.main()

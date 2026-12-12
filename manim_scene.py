# -*- coding: utf-8 -*-
"""Short vertical renderizado en GitHub Actions con Manim (calidad profesional).

Lee guion.json (commit en este repo) y anima cada escena:
titulo con GrowFromCenter, personaje por formas con FadeIn, caption palabra
por palabra (LaggedStart) y zoom de camara. Sin usar la PC del usuario.
"""
import json
import os

from manim import *

config.pixel_width = 720
config.pixel_height = 1280
config.frame_rate = 30


def _wrap(texto, ancho=17):
    palabras = (texto or "").split()
    lineas, actual = [], ""
    for p in palabras:
        prueba = (actual + " " + p).strip()
        if len(prueba) <= ancho or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    return lineas


def _personaje(estilo):
    cabeza = Circle(radius=0.42, color=YELLOW_E, fill_color="#FFDCB0", fill_opacity=1)
    cuerpo = RoundedRectangle(corner_radius=0.18, width=0.78, height=1.05,
                              color=BLUE_E, fill_color="#3478D8", fill_opacity=1)
    cuerpo.next_to(cabeza, DOWN, buff=0.06)
    ojo_i = Dot(point=cabeza.get_center() + LEFT * 0.16 + UP * 0.05, radius=0.045, color=BLACK)
    ojo_d = Dot(point=cabeza.get_center() + RIGHT * 0.16 + UP * 0.05, radius=0.045, color=BLACK)
    boca = Arc(radius=0.14, start_angle=200 * DEGREES, angle=140 * DEGREES, color=BLACK)
    boca.move_to(cabeza.get_center() + DOWN * 0.16)
    grupo = VGroup(cuerpo, cabeza, ojo_i, ojo_d, boca)
    if estilo == "noir":
        for m in grupo:
            m.set_fill(color="#10142e", opacity=1).set_stroke(color="#8cb4f0", width=5)
    elif estilo == "minimalista":
        circulo = Circle(radius=0.55, color="#453d33", fill_color="#F5C542", fill_opacity=1).shift(DOWN * 0.3)
        cuadrado = Square(side_length=0.7, color="#453d33", fill_color="#E8B4B8", fill_opacity=1)
        cuadrado.rotate(18 * DEGREES)
        return VGroup(circulo, cuadrado)
    elif estilo == "accion":
        # Gallo ninja por formas
        cuerpo_g = Ellipse(width=1.15, height=0.85, color="#3c3020", fill_color="#F5F0DC", fill_opacity=1)
        cabeza_g = Circle(radius=0.34, color="#3c3020", fill_color="#F5F0DC", fill_opacity=1)
        cabeza_g.next_to(cuerpo_g, UP + RIGHT, buff=0.12)
        cresta = VGroup(*[Circle(radius=0.11, color="#a01824", fill_color="#D63031", fill_opacity=1)
                          .next_to(cabeza_g, UP, buff=0.02).shift(LEFT * (0.16 - i * 0.16) + UP * 0.04) for i in range(3)])
        banda = Rectangle(width=0.72, height=0.14, color="#a01824", fill_color="#C02638", fill_opacity=1)
        banda.move_to(cabeza_g.get_center() + UP * 0.10)
        return VGroup(cuerpo_g, cabeza_g, cresta, banda)
    else:
        # Sombrero historieta
        ala = Rectangle(width=1.15, height=0.09, color="#6b5320", fill_color="#E8C05A", fill_opacity=1)
        copa = RoundedRectangle(corner_radius=0.08, width=0.62, height=0.34,
                                color="#6b5320", fill_color="#E8C05A", fill_opacity=1)
        copa.next_to(ala, UP, buff=0.0)
        ala.next_to(cabeza, UP, buff=0.30)
        copa.next_to(ala, UP, buff=0.02)
        grupo.add(ala, copa)
    return grupo


class ShortScene(Scene):
    def construct(self):
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guion.json")
        with open(ruta, encoding="utf-8") as f:
            guion = json.load(f)
        estilo = str(guion.get("estilo") or "historieta")
        titulo = Text(guion.get("titulo", ""), font_size=52, weight=BOLD, color=YELLOW)
        titulo.to_edge(UP, buff=0.7)
        if titulo.width > 6.4:
            titulo.scale(6.4 / titulo.width)
        self.camera.background_color = "#18102e" if estilo == "noir" else "#172554"
        self.play(GrowFromCenter(titulo), run_time=0.7)
        total = sum(float(e.get("segundos") or 3.5) for e in guion.get("escenas", []))
        hecho = 0.0
        barra_fondo = RoundedRectangle(corner_radius=0.08, width=6.2, height=0.16,
                                       color=WHITE, fill_opacity=0.15, stroke_width=3)
        barra_fondo.to_edge(DOWN, buff=0.45)
        self.add(barra_fondo)
        for esc in guion.get("escenas", []):
            seg = float(esc.get("segundos") or 3.5)
            personaje = _personaje(estilo)
            personaje.move_to(UP * 0.4)
            gancho = Text(esc.get("gancho_visual", "")[:60], font_size=30, color=WHITE)
            if gancho.width > 6.2:
                gancho.scale(6.2 / gancho.width)
            gancho.next_to(personaje, UP, buff=0.35)
            caption_txt = esc.get("texto_pantalla") or esc.get("texto") or ""
            palabras = []
            y = -2.2
            for ln in _wrap(caption_txt, 17):
                linea = Text(ln, font_size=46, weight=BOLD, color=WHITE)
                if linea.width > 6.4:
                    linea.scale(6.4 / linea.width)
                linea.move_to(RIGHT * 0 + DOWN * 0 + UP * y)
                palabras.append(linea)
                y -= 0.62
            self.play(FadeIn(personaje, shift=UP * 0.3, scale=0.85),
                      FadeIn(gancho, shift=LEFT * 0.3), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(p, scale=1.25) for p in palabras], lag_ratio=0.4),
                      run_time=max(0.8, seg * 0.62))
            self.play(personaje.animate.scale(1.06), run_time=seg * 0.3)
            self.play(FadeOut(personaje), FadeOut(gancho),
                      *[FadeOut(p) for p in palabras], run_time=0.4)
            hecho += seg
            barra = RoundedRectangle(corner_radius=0.05, width=6.2 * hecho / max(0.1, total), height=0.09,
                                     color=YELLOW, fill_color=YELLOW, fill_opacity=1, stroke_width=0)
            barra.align_to(barra_fondo, LEFT)
            barra.move_to(barra_fondo.get_center(), aligned_edge=LEFT)
            self.add(barra)
        self.wait(0.4)

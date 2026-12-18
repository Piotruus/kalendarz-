package pl.adwent;

import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;

/**
 * Tło okna rysowane czcionką z paczki zasobów (assets/adwent/font/gui.json).
 * Tytuł okna = glif wielkiego obrazka, przesunięty znakami o ujemnej szerokości.
 * Wymiary muszą zgadzać się z tools/gui_art.py (EX=14: obrazek wystaje 14 px na lewo od okna).
 */
public final class GuiFont {
    public static final Key FONT = Key.key("adwent", "gui");
    private static final char CALENDAR = '\uE000', CLAIM = '\uE010';

    private GuiFont() {}

    /** Znaki przesuwające kursor o px pikseli (ujemne = w lewo). */
    static String shift(int px) {
        StringBuilder sb = new StringBuilder();
        int n = Math.abs(px);
        char base = px < 0 ? '\uE100' : '\uE200';
        for (int i = 0; i < 10; i++) if ((n & (1 << i)) != 0) sb.append((char) (base + i));
        return sb.toString();
    }

    private static Component glyphs(String s) {
        return Component.text(s).font(FONT).color(NamedTextColor.WHITE);
    }

    /** Tytuł (tło) okna kalendarza: tytuł startuje 8 px od lewej krawędzi okna, obrazek zaczyna się 14 px wcześniej. */
    public static Component calendar() {
        return glyphs(shift(-(8 + 14)) + CALENDAR);
    }

    /** Tytuł (tło) okna odbioru nagrody. */
    public static Component claim() {
        return glyphs(shift(-8) + CLAIM);
    }
}

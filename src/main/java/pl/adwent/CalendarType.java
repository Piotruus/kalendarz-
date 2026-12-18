package pl.adwent;

/** Jeden typ: zwykły Kalendarz Adwentowy (zostawiony jako enum, żeby dane i API były spójne). */
public enum CalendarType {
    STANDARD("Kalendarz Adwentowy", "standard", 2.4, 24, 6);

    public final String display;
    public final String key;
    public final double defScale;
    public final int defDays;
    public final int defCols;

    CalendarType(String display, String key, double defScale, int defDays, int defCols) {
        this.display = display;
        this.key = key;
        this.defScale = defScale;
        this.defDays = defDays;
        this.defCols = defCols;
    }

    /** Model z paczki zasobów (namespace:id) */
    public String model() {
        return "adwent:house_" + key;
    }

    public CalendarType next() {
        return this;
    }

    /** Starsze dane (small/large/huge) są traktowane jako zwykły kalendarz. */
    public static CalendarType parse(String s) {
        return STANDARD;
    }
}

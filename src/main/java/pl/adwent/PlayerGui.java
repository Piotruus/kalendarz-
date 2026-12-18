package pl.adwent;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextDecoration;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.inventory.ItemFlag;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;

import java.util.*;

/**
 * Menu graczy. Okno kalendarza ma tło z paczki tekstur: prezenty różnych rozmiarów w drewnianym domku z laskami cukrowymi.
 * Każdy prezent ma plakietkę z numerem (kolor = stan), większe prezenty pokazują ikonę nagrody i zegar/ptaszek.
 * Bez paczki tekstur działa zwykły widok z ramką (fallback).
 */
public final class PlayerGui {
    private PlayerGui() {}

    /** Układ prezentów 9x5: {kolumna, wiersz, szerokość, wysokość, dzień} - zgodny z tools/gui_art.py (PIECES). */
    static final int[][] PIECES = {
            {0, 0, 2, 2, 22}, {2, 0, 1, 1, 14}, {3, 0, 1, 2, 3}, {4, 0, 1, 1, 20}, {5, 0, 2, 2, 21}, {7, 0, 1, 1, 9}, {8, 0, 1, 2, 5},
            {2, 1, 1, 1, 17}, {4, 1, 1, 1, 2}, {7, 1, 1, 1, 11}, {0, 2, 3, 2, 24}, {3, 2, 1, 1, 7}, {4, 2, 2, 1, 12}, {6, 2, 1, 2, 1},
            {7, 2, 2, 2, 23}, {3, 3, 1, 1, 16}, {4, 3, 2, 1, 8}, {0, 4, 1, 1, 19}, {1, 4, 1, 1, 4}, {2, 4, 1, 1, 15}, {3, 4, 2, 1, 6},
            {5, 4, 1, 1, 13}, {6, 4, 2, 1, 10}, {8, 4, 1, 1, 18}};

    // ------------------------------------------------------------ pomocnicze
    static List<Component> rewardLines(RewardManager.Reward r) {
        List<Component> l = new ArrayList<>();
        for (ItemStack it : r.items) {
            ItemMeta im = it.getItemMeta();
            Component nm = (im != null && im.hasDisplayName() && im.displayName() != null)
                    ? im.displayName() : Component.translatable(it.getType().translationKey());
            l.add(Component.text("▪ ", NamedTextColor.DARK_GRAY)
                    .append(Component.text(it.getAmount() + "x ", NamedTextColor.GOLD))
                    .append(nm.colorIfAbsent(NamedTextColor.WHITE))
                    .decoration(TextDecoration.ITALIC, false));
        }
        if (!r.commands.isEmpty()) l.add(Msg.c("<dark_gray>▪ <light_purple>+ nagroda specjalna"));
        if (l.isEmpty()) l.add(Msg.c("<dark_gray>(brak nagrody)"));
        return l;
    }

    static ItemStack named(ItemStack it, String name, List<Component> lore, boolean glint) {
        ItemMeta im = it.getItemMeta();
        im.displayName(Msg.c(name));
        im.lore(lore);
        im.addItemFlags(ItemFlag.HIDE_ATTRIBUTES, ItemFlag.HIDE_ADDITIONAL_TOOLTIP);
        if (glint) im.setEnchantmentGlintOverride(true);
        it.setItemMeta(im);
        return it;
    }

    static String availText(CalendarManager m, AdventCalendar c) {
        int a = m.availableDay(c);
        if (a == 0) return "od 1 grudnia";
        if (a >= 99) return "wszystkie";
        return "dni 1–" + a;
    }

    static String key(CalendarManager.DayState st) {
        return switch (st) {
            case CLAIMED -> "claimed";
            case AVAILABLE -> "avail";
            case MISSED -> "missed";
            default -> "locked";
        };
    }

    static String[] grad(CalendarManager.DayState st) {
        return switch (st) {
            case CLAIMED -> Gui.GREEN;
            case AVAILABLE -> Gui.GOLD;
            case MISSED -> new String[]{"#9e9e9e", "#cfcfcf"};
            default -> new String[]{"#7f9bff", "#5b73d6"};
        };
    }

    /** Opis dnia (tooltip): prezent, status i podpowiedzi. */
    static List<Component> dayLore(int d, CalendarManager.DayState st, RewardManager.Reward r) {
        List<Component> l = new ArrayList<>();
        l.add(Msg.c(Gui.sep()));
        l.add(Msg.c(Msg.gl("🎁 Prezent:", "#ffd166", "#ff9f43")));
        l.addAll(rewardLines(r));
        l.add(Msg.c(Gui.sep()));
        switch (st) {
            case CLAIMED -> l.add(Msg.c("<green>✔ Odebrane"));
            case AVAILABLE -> {
                l.add(Msg.c("<yellow>★ Gotowe do odebrania!"));
                l.add(Msg.c(""));
                l.add(Msg.c(Gui.hint("LPM: odbierz od razu")));
                l.add(Msg.c(Gui.hint("PPM: podgląd nagrody")));
            }
            case FUTURE -> l.add(Msg.c("<aqua>🕒 Odblokuje się <white>" + d + " grudnia"));
            case MISSED -> l.add(Msg.c("<gray>✖ Nie można już odebrać"));
            default -> l.add(Msg.c("<aqua>🕒 Otworzy się <white>1 grudnia"));
        }
        return l;
    }

    /** Zwykła ikona dnia (widok bez tekstur). */
    static ItemStack plainDayItem(int d, CalendarManager.DayState st, RewardManager.Reward r) {
        String t = "Dzień #" + d;
        List<Component> lore = dayLore(d, st, r);
        if (st == CalendarManager.DayState.CLAIMED) {
            ItemStack it = r.items.isEmpty() ? new ItemStack(Material.LIME_DYE) : r.items.get(0).clone();
            it.setAmount(1);
            return named(it, Msg.g(t + " ✔", Gui.GREEN[0], Gui.GREEN[1]), lore, false);
        }
        if (st == CalendarManager.DayState.AVAILABLE)
            return named(new ItemStack(Material.ENDER_CHEST, Math.min(64, d)), Msg.g(t, Gui.GOLD[0], Gui.GOLD[1]), lore, true);
        Material m = st == CalendarManager.DayState.MISSED ? Material.GRAY_STAINED_GLASS : Material.BLUE_STAINED_GLASS;
        String[] g = grad(st);
        return named(new ItemStack(m, Math.min(64, d)), Msg.g(t, g[0], g[1]), lore, false);
    }

    // ============================================================ wybór kalendarza
    public static final class Pick extends Gui.Menu {
        private final Map<Integer, String> slotId = new HashMap<>();

        public Pick(AdwentPlugin plugin, Player viewer) {
            super(plugin);
            inv = Bukkit.createInventory(this, 54, Msg.c(Gui.title("Wybierz kalendarz", Gui.WARM)));
            Gui.frame(inv);
            CalendarManager m = plugin.calendars();
            int i = 0;
            for (AdventCalendar c : m.all()) {
                if (!c.spawned() || i >= Gui.GRID.length) continue;
                int n = m.days(c.type), done = 0;
                for (int d = 1; d <= n; d++) if (m.state(viewer.getUniqueId(), c, d) == CalendarManager.DayState.CLAIMED) done++;
                inv.setItem(Gui.GRID[i], Gui.model(c.type.model(), Msg.g(c.title(), Gui.WARM[0], Gui.WARM[1]),
                        Gui.sep(), Gui.kv("Postęp", done + " / " + n), "<gray>" + Gui.bar(done, n),
                        Gui.kv("Świat", c.world), Gui.sep(), Gui.hint("Kliknij, aby otworzyć")));
                slotId.put(Gui.GRID[i], c.id);
                i++;
            }
            inv.setItem(49, Gui.btn(Material.OAK_DOOR, "Zamknij", Gui.RED));
        }

        @Override boolean adminOnly() { return false; }

        @Override
        void click(InventoryClickEvent e) {
            if (!top(e)) return;
            Player p = (Player) e.getWhoClicked();
            if (e.getSlot() == 49) { p.closeInventory(); return; }
            String id = slotId.get(e.getSlot());
            AdventCalendar c = id == null ? null : plugin.calendars().get(id);
            if (c != null) new Cal(plugin, c, p).open(p);
        }
    }

    // ============================================================ widok kalendarza gracza
    public static final class Cal extends Gui.Menu {
        private final AdventCalendar c;
        private final Player viewer;
        private final boolean custom;
        private final int sPending, sClose, sInfo;
        private final Map<Integer, Integer> slotDay = new HashMap<>();

        public Cal(AdwentPlugin plugin, AdventCalendar c, Player viewer) {
            super(plugin);
            this.c = c;
            this.viewer = viewer;
            this.custom = plugin.calendars().useCustomGui(viewer) && plugin.calendars().days(c.type) <= 24;
            if (custom) {
                inv = Bukkit.createInventory(this, 54, GuiFont.calendar());
                sPending = 49;
                sClose = 53;
                sInfo = 45;
            } else {
                inv = Bukkit.createInventory(this, 54, Msg.c(Gui.title(c.type.display, Gui.WARM)));
                sPending = 48;
                sClose = 49;
                sInfo = 50;
            }
            render();
        }

        @Override boolean adminOnly() { return false; }

        void render() {
            if (custom) renderCustom();
            else renderPlain();
        }

        private ItemStack pendingItem(int pend) {
            if (pend > 0) {
                ItemStack chest = Gui.btn(Material.CHEST, "Nieodebrane nagrody", Gui.GOLD,
                        Gui.sep(), Gui.kv("Czeka", pend + " przedm."), "<gray>Nie zmieściły się w ekwipunku.", "", Gui.hint("Kliknij, aby odebrać"));
                ItemMeta im = chest.getItemMeta();
                im.setEnchantmentGlintOverride(true);
                chest.setItemMeta(im);
                return chest;
            }
            return Gui.btn(Material.CHEST, "Skrzynia nagród", Gui.AQUA, "<gray>Brak nieodebranych nagród.");
        }

        private ItemStack closeItem() {
            return custom ? named(Gui.model("adwent:ui/close", "x"), Msg.g("Zamknij", Gui.RED[0], Gui.RED[1]), List.of(), false)
                    : Gui.btn(Material.OAK_DOOR, "Zamknij", Gui.RED);
        }

        private ItemStack infoItem(int done, int n, int ready) {
            List<Component> lore = new ArrayList<>();
            for (String l : new String[]{Gui.sep(), Gui.kv("Odebrano", done + " / " + n), "<gray>" + Gui.bar(done, n),
                    Gui.kv("Do odebrania", ready > 0 ? "<yellow>" + ready : "0"), Gui.kv("Dostępne", availText(plugin.calendars(), c)), Gui.sep(),
                    "<gray>LPM: <white>odbierz   <gray>PPM: <white>podgląd"}) lore.add(Msg.c(l));
            ItemStack base = custom ? Gui.model("adwent:ui/info", "x") : new ItemStack(Material.BOOK);
            return named(base, Msg.g("Twój postęp", Gui.AQUA[0], Gui.AQUA[1]), lore, false);
        }

        /** Czy komórka (i, j) prezentu o rozmiarze w x h pokazuje ikonę nagrody. */
        private static boolean rewardCell(int w, int h, int i, int j) {
            int area = w * h;
            if (area >= 4) return i == w / 2 && j == 0;
            if (area == 2) return w == 2 ? (i == 1 && j == 0) : (i == 0 && j == 1);
            return false;
        }

        private void renderCustom() {
            inv.clear();
            slotDay.clear();
            CalendarManager m = plugin.calendars();
            UUID u = viewer.getUniqueId();
            int n = m.days(c.type), done = 0, ready = 0;
            for (int[] pc : PIECES) {
                int c0 = pc[0], r0 = pc[1], w = pc[2], h = pc[3], d = pc[4];
                if (d > n) continue;
                CalendarManager.DayState st = m.state(u, c, d);
                RewardManager.Reward r = plugin.rewards().get(c.type, d);
                boolean claimed = st == CalendarManager.DayState.CLAIMED, avail = st == CalendarManager.DayState.AVAILABLE;
                if (claimed) done++;
                if (avail) ready++;
                String[] g = grad(st);
                String title = Msg.g("Dzień #" + d + (claimed ? " ✔" : ""), g[0], g[1]);
                List<Component> lore = dayLore(d, st, r);
                int area = w * h;
                for (int j = 0; j < h; j++) {
                    for (int i = 0; i < w; i++) {
                        int slot = (r0 + j) * 9 + (c0 + i);
                        ItemStack it;
                        if (i == 0 && j == 0) {
                            it = Gui.model("adwent:ui/plate_" + key(st) + "_" + d, "x");
                        } else if (area >= 4 && i == w - 1 && j == h - 1) {
                            it = Gui.model("adwent:ui/icon_" + key(st), "x");
                        } else if (!claimed && rewardCell(w, h, i, j)) {
                            it = r.items.isEmpty() ? new ItemStack(Material.NETHER_STAR) : r.items.get(0).clone();
                        } else {
                            it = Gui.model(claimed ? "adwent:ui/veil" : "adwent:ui/empty", "x");
                        }
                        inv.setItem(slot, named(it, title, lore, avail && i == 0 && j == 0));
                        slotDay.put(slot, d);
                    }
                }
            }
            inv.setItem(sInfo, infoItem(done, n, ready));
            inv.setItem(sPending, pendingItem(m.pendingCount(u)));
            inv.setItem(sClose, closeItem());
        }

        private void renderPlain() {
            Gui.frame(inv);
            slotDay.clear();
            CalendarManager m = plugin.calendars();
            UUID u = viewer.getUniqueId();
            int n = m.days(c.type), done = 0, ready = 0;
            for (int d = 1; d <= n && d <= Gui.GRID28.length; d++) {
                CalendarManager.DayState st = m.state(u, c, d);
                if (st == CalendarManager.DayState.CLAIMED) done++;
                if (st == CalendarManager.DayState.AVAILABLE) ready++;
                inv.setItem(Gui.GRID28[d - 1], plainDayItem(d, st, plugin.rewards().get(c.type, d)));
                slotDay.put(Gui.GRID28[d - 1], d);
            }
            inv.setItem(4, Gui.model(c.type.model(), Msg.g(c.title(), Gui.WARM[0], Gui.WARM[1]),
                    Gui.sep(), Gui.kv("Postęp", done + " / " + n), "<gray>" + Gui.bar(done, n),
                    Gui.kv("Do odebrania", ready > 0 ? "<yellow>" + ready : "0"),
                    Gui.kv("Dostępne", availText(m, c)), Gui.sep()));
            inv.setItem(sPending, pendingItem(m.pendingCount(u)));
            inv.setItem(sClose, closeItem());
            inv.setItem(sInfo, infoItem(done, n, ready));
        }

        @Override
        void click(InventoryClickEvent e) {
            if (!top(e)) return;
            Player p = (Player) e.getWhoClicked();
            CalendarManager m = plugin.calendars();
            int s = e.getSlot();
            Integer d = slotDay.get(s);
            if (d != null) {
                CalendarManager.DayState st = m.state(p.getUniqueId(), c, d);
                if (e.isRightClick() || st != CalendarManager.DayState.AVAILABLE) {
                    new Claim(plugin, c, d, p).open(p);
                } else {
                    m.open(p, c, d, false);
                    render();
                }
                return;
            }
            if (s == sPending) {
                if (m.pendingCount(p.getUniqueId()) > 0) {
                    m.claimPending(p);
                    render();
                }
            } else if (s == sClose) {
                p.closeInventory();
            }
        }
    }

    // ============================================================ podgląd i odbiór nagrody
    public static final class Claim extends Gui.Menu {
        private static final int[] PREVIEW = {10, 11, 12, 13, 14, 15, 16};
        private final AdventCalendar c;
        private final int day;
        private final Player viewer;
        private final boolean custom;

        public Claim(AdwentPlugin plugin, AdventCalendar c, int day, Player viewer) {
            super(plugin);
            this.c = c;
            this.day = day;
            this.viewer = viewer;
            this.custom = plugin.calendars().useCustomGui(viewer);
            inv = Bukkit.createInventory(this, 27, custom ? GuiFont.claim() : Msg.c(Gui.title("Dzień #" + day, Gui.GOLD)));
            render();
        }

        @Override boolean adminOnly() { return false; }

        private ItemStack previewClone(ItemStack src) {
            ItemStack it = src.clone();
            ItemMeta im = it.getItemMeta();
            List<Component> lore = im.lore() != null ? new ArrayList<>(im.lore()) : new ArrayList<>();
            lore.add(Msg.c("<dark_gray>Podgląd nagrody"));
            im.lore(lore);
            it.setItemMeta(im);
            return it;
        }

        void render() {
            CalendarManager m = plugin.calendars();
            CalendarManager.DayState st = m.state(viewer.getUniqueId(), c, day);
            RewardManager.Reward r = plugin.rewards().get(c.type, day);
            int[] prev = custom ? new int[]{1, 2, 3, 4, 5, 6, 7} : PREVIEW;
            if (custom) inv.clear(); else { Gui.frame(inv); for (int s : PREVIEW) inv.setItem(s, null); }

            for (int i = 0; i < r.items.size() && i < prev.length; i++) inv.setItem(prev[i], previewClone(r.items.get(i)));
            if (r.items.isEmpty()) inv.setItem(prev[3], Gui.btn(Material.NETHER_STAR, "Nagroda specjalna", Gui.PURPLE, "<gray>Niespodzianka po otwarciu!"));

            List<Component> lore = new ArrayList<>();
            lore.add(Msg.c(Gui.sep()));
            lore.addAll(rewardLines(r));
            lore.add(Msg.c(Gui.sep()));
            String name, model;
            boolean glint = false;
            Material plain;
            if (st == CalendarManager.DayState.AVAILABLE) {
                lore.add(Msg.c(Gui.hint("Kliknij, aby odebrać!")));
                name = Msg.g("Odbierz nagrodę!", Gui.GREEN[0], Gui.GREEN[1]); model = "claim_avail"; plain = Material.LIME_CONCRETE; glint = true;
            } else if (st == CalendarManager.DayState.CLAIMED) {
                lore.add(Msg.c("<green>✔ Już odebrane"));
                name = Msg.g("Odebrane", Gui.GREEN[0], Gui.GREEN[1]); model = "claim_claimed"; plain = Material.GREEN_CONCRETE;
            } else if (st == CalendarManager.DayState.MISSED) {
                lore.add(Msg.c("<gray>Tego dnia nie można już odebrać."));
                name = Msg.g("Niedostępne", "#9e9e9e", "#cfcfcf"); model = "claim_missed"; plain = Material.GRAY_CONCRETE;
            } else {
                lore.add(Msg.c(st == CalendarManager.DayState.FUTURE ? "<aqua>🕒 Odblokuje się " + day + " grudnia" : "<aqua>🕒 Kalendarz otworzy się 1 grudnia"));
                name = Msg.g("Zablokowane", "#ff6b6b", "#c44d58"); model = "claim_locked"; plain = Material.RED_CONCRETE;
            }
            ItemStack button = custom ? Gui.model("adwent:ui/" + model, "x") : new ItemStack(plain);
            inv.setItem(22, named(button, name, lore, glint));
            if (custom) {
                inv.setItem(18, named(Gui.model("adwent:ui/back", "x"), Msg.g("« Wróć", Gui.AQUA[0], Gui.AQUA[1]), List.of(), false));
                inv.setItem(26, named(Gui.model("adwent:ui/close", "x"), Msg.g("Zamknij", Gui.RED[0], Gui.RED[1]), List.of(), false));
            } else {
                inv.setItem(18, Gui.btn(Material.ARROW, "« Wróć", Gui.AQUA));
                inv.setItem(26, Gui.btn(Material.OAK_DOOR, "Zamknij", Gui.RED));
            }
        }

        @Override
        void click(InventoryClickEvent e) {
            if (!top(e)) return;
            Player p = (Player) e.getWhoClicked();
            switch (e.getSlot()) {
                case 22 -> {
                    if (plugin.calendars().state(p.getUniqueId(), c, day) == CalendarManager.DayState.AVAILABLE) {
                        plugin.calendars().open(p, c, day, false);
                        new Cal(plugin, c, p).open(p);
                    }
                }
                case 18 -> new Cal(plugin, c, p).open(p);
                case 26 -> p.closeInventory();
                default -> {}
            }
        }
    }
}

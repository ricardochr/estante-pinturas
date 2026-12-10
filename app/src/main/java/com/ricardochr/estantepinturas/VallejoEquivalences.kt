package com.ricardochr.estantepinturas

import android.content.Context
import org.json.JSONObject

/**
 * Equivalencias de las cartas de color oficiales de Vallejo (assets/vallejo_equivalences.json, generado con
 * tools/vallejo_equivalences.py y tools/vallejo_replacements.py):
 *  - eq: grupos de códigos de Vallejo que las tablas dan como equivalentes (Game Color, Game Air vieja y nueva,
 *    Hobby Paint, Model Color, Mecha, imprimaciones), con su equivalente de Citadel (por nombre) y Mr. Color.
 *  - repl: pinturas descontinuadas o que no aparecen en las cartas 2026, con su reemplazo vigente.
 */
class EquivalenceGroup(val codes: List<String>, val citadel: List<String>, val mrColor: List<String>)

enum class ReplacementBy(val label: String) {
    TABLE("según la tabla de equivalencias de Vallejo"),
    NUMBER("misma referencia en la gama nueva"),
    NAME("mismo nombre en una gama vigente"),
    COLOR("el color más parecido de una gama vigente"),
}

class VallejoReplacement(val discontinued: Boolean, val to: String?, val by: ReplacementBy?)

// i18n:off — nombres de marcas y líneas para comparar; no se traducen
object VallejoEquivalences {
    @Volatile private var groups: List<EquivalenceGroup>? = null
    @Volatile private var repl: Map<String, VallejoReplacement> = emptyMap()

    fun load(context: Context) {
        if (groups != null) return
        synchronized(this) {
            if (groups != null) return
            try {
                val text = context.assets.open("vallejo_equivalences.json").bufferedReader(Charsets.UTF_8).use { it.readText() }
                parse(text)
            } catch (e: Exception) {
                groups = emptyList()
            }
        }
    }

    /** Separado de [load] para las pruebas. */
    fun parse(text: String) {
        val o = JSONObject(text)
        val eq = o.optJSONArray("eq")
        val gs = ArrayList<EquivalenceGroup>()
        if (eq != null) {
            for (i in 0 until eq.length()) {
                val g = eq.getJSONObject(i)
                fun list(k: String) = g.optJSONArray(k)?.let { a -> (0 until a.length()).map { a.getString(it) } } ?: emptyList()
                gs += EquivalenceGroup(list("codes"), list("citadel"), list("mrcolor"))
            }
        }
        val r = HashMap<String, VallejoReplacement>()
        o.optJSONObject("repl")?.let { rj ->
            for (k in rj.keys()) {
                val v = rj.getJSONObject(k)
                val by = when (v.optString("by")) {
                    "tabla" -> ReplacementBy.TABLE
                    "número" -> ReplacementBy.NUMBER
                    "nombre" -> ReplacementBy.NAME
                    "color" -> ReplacementBy.COLOR
                    else -> null
                }
                r[k] = VallejoReplacement(v.optString("status") == "desc", v.optString("to").ifBlank { null }, by)
            }
        }
        repl = r
        groups = gs
    }

    private fun isVallejo(p: Paint) = brandKey(p.brand) == brandKey("Vallejo") && p.code.isNotBlank()

    /** Grupos donde aparece la pintura: por código si es Vallejo, por nombre si es Citadel, por código si es Mr. Color. */
    fun groupsFor(p: Paint): List<EquivalenceGroup> {
        val gs = groups ?: return emptyList()
        val code = p.code.trim()
        return when {
            isVallejo(p) -> gs.filter { code in it.codes }
            brandKey(p.brand) == brandKey("Citadel") -> gs.filter { g -> g.citadel.any { norm(it) == norm(p.name) } }
            brandKey(p.brand) == brandKey("Mr. Hobby") && code.isNotBlank() -> gs.filter { g -> g.mrColor.any { it.equals(code, true) } }
            else -> emptyList()
        }
    }

    fun replacementFor(p: Paint): VallejoReplacement? = if (isVallejo(p)) repl[p.code.trim()] else null
}

/** Una equivalencia ya resuelta contra el catálogo: la pintura si existe, o el texto que da la carta. */
class ResolvedEquivalent(val paint: Paint?, val label: String)

/**
 * Equivalentes de [p] según las cartas de Vallejo, resueltos contra [catalog]. No incluye a la propia pintura.
 * Citadel se busca por nombre (prefiere Base y Layer sobre Air), Mr. Color por código.
 */
fun equivalentsOf(p: Paint, catalog: List<Paint>): List<ResolvedEquivalent> {
    val gs = VallejoEquivalences.groupsFor(p)
    if (gs.isEmpty()) return emptyList()
    val vallejo = catalog.filter { brandKey(it.brand) == brandKey("Vallejo") && it.code.isNotBlank() }.associateBy { it.code.trim() }
    val citadel = catalog.filter { brandKey(it.brand) == brandKey("Citadel") }.groupBy { norm(it.name) }
    val mr = catalog.filter { brandKey(it.brand) == brandKey("Mr. Hobby") && it.code.isNotBlank() }.associateBy { it.code.trim().uppercase() }
    val out = LinkedHashMap<String, ResolvedEquivalent>()
    for (g in gs) {
        for (c in g.codes) {
            val hit = vallejo[c]
            if (hit?.id == p.id || c == p.code.trim() && brandKey(p.brand) == brandKey("Vallejo")) continue
            out.putIfAbsent("v$c", ResolvedEquivalent(hit, "Vallejo $c"))
        }
        for (n in g.citadel) {
            val hits = citadel[norm(n)].orEmpty()
            val hit = hits.firstOrNull { !it.line.equals("Air", true) } ?: hits.firstOrNull()
            if (hit?.id == p.id || brandKey(p.brand) == brandKey("Citadel") && norm(n) == norm(p.name)) continue
            out.putIfAbsent("c" + norm(n), ResolvedEquivalent(hit, "Citadel $n"))
        }
        for (c in g.mrColor) {
            val hit = mr[c.uppercase()]
            if (hit?.id == p.id) continue
            out.putIfAbsent("m$c", ResolvedEquivalent(hit, "Mr. Color $c"))
        }
    }
    return out.values.toList()
}
// i18n:on

package com.ricardochr.estantepinturas.ui

import com.ricardochr.estantepinturas.*

import com.ricardochr.estantepinturas.tr

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp

/**
 * Ficha de una pintura: si Vallejo la descontinuó (o no está en sus cartas 2026), su reemplazo vigente; y sus
 * equivalentes según las tablas de las cartas de Vallejo (otras gamas de Vallejo, Citadel, Mr. Color).
 * No dibuja nada si no hay datos para la pintura.
 */
@Composable
fun EquivalenceSection(paint: Paint, catalog: List<Paint>, inventory: List<Paint>, onOpen: (Paint) -> Unit) {
    val context = LocalContext.current
    remember { VallejoEquivalences.load(context.applicationContext) }
    val repl = remember(paint.id) { VallejoEquivalences.replacementFor(paint) }
    val eqs = remember(paint.id, catalog) { equivalentsOf(paint, catalog) }
    if (repl == null && eqs.isEmpty()) return
    val owned = remember(inventory) { inventory.map { it.id }.toHashSet() }
    val vallejoByCode = remember(catalog) {
        catalog.filter { brandKey(it.brand) == brandKey("Vallejo") && it.code.isNotBlank() }.associateBy { it.code.trim() }
    }
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        if (repl != null) {
            Surface(color = MaterialTheme.colorScheme.tertiaryContainer, shape = RoundedCornerShape(12.dp)) {
                Column(Modifier.fillMaxWidth().padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(
                        if (repl.discontinued) tr("Vallejo la descontinuó") else tr("No aparece en las cartas de colores 2026 de Vallejo"),
                        style = MaterialTheme.typography.titleSmall,
                        color = MaterialTheme.colorScheme.onTertiaryContainer,
                    )
                    val to = repl.to?.let { vallejoByCode[it] }
                    if (to != null) {
                        Text(tr("Reemplazo vigente:"), style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onTertiaryContainer)
                        EquivalentRow(ResolvedEquivalent(to, to.code), to.id in owned, onOpen)
                        repl.by?.let {
                            Text("(" + trData(it.label) + ")", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onTertiaryContainer)
                        }
                    } else {
                        Text(
                            tr("Vallejo no publica un reemplazo y no encontré uno parecido en sus gamas vigentes."),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onTertiaryContainer,
                        )
                    }
                }
            }
        }
        if (eqs.isNotEmpty()) {
            Text(tr("Equivalencias (cartas de Vallejo)"), style = MaterialTheme.typography.titleSmall)
            eqs.forEach { e -> EquivalentRow(e, e.paint?.id in owned, onOpen) }
        }
    }
}

@Composable
private fun EquivalentRow(e: ResolvedEquivalent, owned: Boolean, onOpen: (Paint) -> Unit) {
    val p = e.paint
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(10.dp))
            .clickable(enabled = p != null) { p?.let(onOpen) }
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Swatch(p?.hex ?: UNKNOWN_HEX, size = 28.dp)
        Column(Modifier.weight(1f)) {
            Text(
                p?.name ?: e.label,
                style = MaterialTheme.typography.bodyMedium,
                fontWeight = if (owned) FontWeight.Bold else FontWeight.Normal,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                if (p != null) listOf(p.brand, p.line, p.code).filter { it.isNotBlank() }.joinToString(" · ") else tr("No está en el catálogo"),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        if (owned) Text(tr("La tienes"), style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary)
    }
}

/** Ficha de una pintura: los sets que la traen, con cuántas de sus pinturas tienes. Tocar uno lo abre. */
@Composable
fun SetsOfPaintSection(sets: List<PaintSet>, inventory: List<Paint>, onOpenSet: (PaintSet) -> Unit) {
    val owned = remember(inventory) { inventory.map { it.id }.toHashSet() }
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(
            if (sets.size == 1) tr("Viene en este set") else tr("Viene en {} sets", sets.size),
            style = MaterialTheme.typography.titleSmall,
        )
        sets.forEach { s ->
            val have = s.paintIds.count { it in owned }
            Row(
                Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(10.dp))
                    .clickable { onOpenSet(s) }
                    .padding(vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Column(Modifier.weight(1f)) {
                    Text(s.name, style = MaterialTheme.typography.bodyMedium, maxLines = 2, overflow = TextOverflow.Ellipsis)
                    Text(
                        listOf(s.brand, s.code).filter { it.isNotBlank() }.joinToString(" · ") +
                            (if (s.custom) " · " + tr("tuyo") else ""),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Text(
                    if (have == s.paintIds.size) tr("Completo") else tr("{} de {}", have, s.paintIds.size),
                    style = MaterialTheme.typography.labelMedium,
                    color = if (have == s.paintIds.size) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
    }
}

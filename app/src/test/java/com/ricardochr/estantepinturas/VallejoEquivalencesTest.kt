package com.ricardochr.estantepinturas

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.io.File

class VallejoEquivalencesTest {
    @Before fun load() {
        val f = listOf(File("src/main/assets/vallejo_equivalences.json"), File("app/src/main/assets/vallejo_equivalences.json")).first { it.exists() }
        VallejoEquivalences.parse(f.readText())
    }

    private fun v(line: String, name: String, code: String) = Paint("Vallejo|$line|$name|$code", "Vallejo", line, name, code, "#808080", "Opaca")

    @Test fun moonYellowTieneGameAirYCitadel() {
        val moon = v("Game Color", "Moon Yellow", "72.005")
        val ga = v("Game Air", "Moon Yellow", "76.005")
        val cit = Paint("Citadel|Layer|Flash Gitz Yellow|", "Citadel", "Layer", "Flash Gitz Yellow", "", "#FFE000", "Opaca")
        val labels = equivalentsOf(moon, listOf(moon, ga, cit))
        assertTrue(labels.any { it.paint?.id == ga.id })
        assertTrue(labels.any { it.paint?.id == cit.id })
        // Y al revés: desde Citadel se ve Moon Yellow
        assertTrue(equivalentsOf(cit, listOf(moon, ga, cit)).any { it.paint?.id == moon.id })
    }

    @Test fun gameAirViejaTieneReemplazo() {
        val r = VallejoEquivalences.replacementFor(v("Game Air (old formula) (descontinuada)", "Barbarian Flesh", "72.771"))
        assertNotNull(r)
        assertTrue(r!!.discontinued)
        assertEquals("76.071", r.to)
    }

    @Test fun unaVigenteNoTieneReemplazo() {
        assertNull(VallejoEquivalences.replacementFor(v("Game Color", "Moon Yellow", "72.005")))
    }
}

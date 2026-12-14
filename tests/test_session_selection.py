import tempfile
import unittest
from pathlib import Path

from astropy.io import fits
import numpy as np

from test_storage_policy import M, fixture


class SessionSelectionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="session selection ")
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name).resolve()
        self.project = M.Project(
            name="Comparison", working_dir=str(self.work), use_master_library=False,
            allow_uncalibrated=True, distortion_correction_enabled=False,
            sessions=[M.Session(name="First Night", enabled=False),
                      M.Session(name="Second Night"),
                      M.Session(name="Third Night")],
        )

    def stage(self, session, *folders, count=1):
        lights_dir = self.work.joinpath(session.name, *folders, "lights")
        lights_dir.mkdir(parents=True)
        (lights_dir.parent / "process").mkdir()
        paths = []
        for index in range(count):
            path = lights_dir / f"light_{index:03d}.fit"
            fits.writeto(path, np.full((16, 24), index + 3000, dtype=np.uint16))
            paths.append(str(path))
        return paths

    def build(self):
        script = M.SirilCommandBuilder(self.project).build()
        self.assertNotIn(self.project.sessions[0].name, script)
        self.assertFalse(any(line.startswith("echo ") for line in script.splitlines()))
        return script

    def test_project_round_trip_and_legacy_default(self):
        legacy = M.Project.from_dict({"sessions": [{"name": "Legacy"}]})
        self.assertTrue(legacy.sessions[0].enabled)
        restored = M.Project.from_dict(self.project.to_dict())
        self.assertEqual([s.enabled for s in restored.sessions], [False, True, True])
        self.assertEqual([s.name for s in restored.enabled_sessions],
                         ["Second Night", "Third Night"])

    def test_osc_uses_only_enabled_folders_and_rejects_a_stale_script(self):
        for session in self.project.sessions:
            self.stage(session, count=3 if not session.enabled else 1)
        self.project.pack_sequences_mode = "auto"
        self.project.pack_threshold = 3
        script = self.build()
        self.assertNotIn("convert light -fitseq", script)
        self.assertIn('Second Night/process/pp_light"', script)
        self.assertIn('Third Night/process/pp_light" all_sessions', script)
        self.assertIn(f'save "{self.work.as_posix()}/Comparison_final.fit"', script)
        self.assertIn("/.osc_subset_", script)
        self.assertNotEqual(script, self.build())

        path = self.work / "run_project.ssf"
        path.write_text(script, encoding="utf-8")
        M.validate_script_session_selection(path, self.project)
        self.project.sessions[0].enabled = True
        with self.assertRaisesRegex(ValueError, "Session selection changed"):
            M.validate_script_session_selection(path, self.project)
        all_sessions = M.SirilCommandBuilder(self.project).build()
        self.assertIn('First Night/process/pp_light"', all_sessions)
        path.write_text(all_sessions, encoding="utf-8")
        M.validate_script_session_selection(path, self.project)
        self.project.sessions[1].enabled = False
        with self.assertRaisesRegex(ValueError, "Session selection changed"):
            M.validate_script_session_selection(path, self.project)

    def test_single_enabled_drizzle_session_uses_its_own_flat(self):
        first, second, third = self.project.sessions
        third.enabled = False
        self.stage(first)
        self.stage(second)
        flat_dir = self.work / second.name / "flats"
        flat_dir.mkdir()
        (flat_dir / "selected.fit").touch()
        self.project.drizzle_enabled = True
        self.project.two_pass = False
        script = self.build()
        self.assertNotIn(third.name, script)
        self.assertNotIn("merge ", script)
        self.assertRegex(script, r"register pp_light[^\n]+ -flat=pp_flat_stacked")

    def test_mosaic_omits_disabled_panels_from_fresh_assembly(self):
        self.project.mosaic_enabled = True
        self.project.panel_background_extraction = False
        for session, panels in zip(self.project.sessions, [("P9",), ("P1", "P2"), ("P1",)]):
            session.panels = [M.Panel(panel_id=panel, lights=self.stage(session, panel))
                              for panel in panels]
        script = self.build()
        self.assertNotIn("P9", script)
        self.assertIn('/P1/process/r_pp_light" ALL_P1', script)
        self.assertIn("/.osc_subset_", script)
        self.assertIn('save "mosaic_00002.fit"', script)
        self.assertNotIn("mosaic_00003.fit", script)

    def test_narrowband_skips_disabled_filter_groups(self):
        first, second, third = self.project.sessions
        self.project.nb_extraction_enabled = True
        self.project.nb_use_osc_broadband = True
        for mosaic in (False, True):
            with self.subTest(mosaic=mosaic):
                self.project.mosaic_enabled = mosaic
                for session, filter_group in ((first, "sii_oiii"), (second, "ha_oiii"),
                                              (third, "ha_oiii")):
                    folders = ("P1",) if mosaic else ()
                    self.stage(session, *folders, filter_group)
                    self.stage(session, *folders)
                    if mosaic:
                        session.panels = [M.Panel(panel_id="P1")]
                script = self.build()
                self.assertIn("seqextract_HaOIII", script)
                self.assertIn("/.osc_subset_", script)
                self.assertIn("Comparison_HOO_final.fit", script)
                self.assertIn("Comparison_broadband_rgb.fit", script)
                self.assertNotIn("Comparison_SHO_final.fit", script)

    def test_low_disk_plan_ignores_a_disabled_night_with_missing_inputs(self):
        project, _, _ = fixture(self.work, nights=3)
        project.sessions[0].enabled = False
        project.sessions[0].panels[0].lights = ["missing.fit"]
        builder = M.SirilCommandBuilder(project)
        script = builder.build()
        plan = builder.storage_bundle.plan
        self.assertTrue(script.startswith(M.SESSION_SELECTION_PREFIX))
        self.assertTrue(plan["inputs"])
        self.assertTrue(all("s000" not in group["directory"] for group in plan["inputs"]))
        self.assertTrue(all("Night 0" not in dst for dst in builder.storage_bundle.finals))

    def test_disabled_night_cannot_supply_the_only_prepared_lights(self):
        self.stage(self.project.sessions[0])
        with self.assertRaisesRegex(ValueError, "No prepared light frames"):
            M.SirilCommandBuilder(self.project).build()

    def test_legacy_builder_refuses_a_shared_folder_with_disabled_inputs(self):
        self.project.sessions[0].work_subdir = self.project.sessions[1].name
        with self.assertRaisesRegex(ValueError, "shares a working folder"):
            M.SirilCommandBuilder(self.project).build()

    def test_cannot_build_with_no_enabled_sessions(self):
        for session in self.project.sessions:
            session.enabled = False
        with self.assertRaisesRegex(ValueError, "Check at least one session"):
            M.SirilCommandBuilder(self.project).build()


if __name__ == "__main__":
    unittest.main()

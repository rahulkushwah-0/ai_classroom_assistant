def test_settings_import() -> None:
    # Import a non-web part of the package to ensure basic wiring works
    from importlib import import_module

    mod = import_module("classroomassist.config.settings")
    assert hasattr(mod, "get_settings")


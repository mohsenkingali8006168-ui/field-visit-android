      - name: Patch Buildozer 1.6.0
        run: |
          python - <<'PY'
          from pathlib import Path
          import buildozer.targets.android as mod

          p = Path(mod.__file__)
          source = p.read_text()

          old = "build_tools_versions.append(parse(version))"
          new = 'if version == "37.0.0":\n                    build_tools_versions.append(parse(version))'

          if old not in source:
              raise RuntimeError("Buildozer source changed; patch not applied")

          source = source.replace(old, new, 1)
          p.write_text(source)

          check = p.read_text()
          if 'if version == "37.0.0":' not in check:
              raise RuntimeError("Patch verification failed")

          print("Buildozer patched successfully:", p)
          PY

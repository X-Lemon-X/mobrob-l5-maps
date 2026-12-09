# Main launch (`mobrob_mapping/launch/main.launch.py`)

One command for the whole mapping stack. It includes the part launch files;
each part can still be started alone.

```bash
ros2 launch mobrob_mapping main.launch.py              # converter + RViz
ros2 launch mobrob_mapping main.launch.py rviz:=false  # converter only
```

| Argument | Default | Meaning |
|---|---|---|
| `use_sim_time` | `true` | Passed on to every part |
| `scan_converter` | `true` | Start [`scan_converter.launch.py`](scan-converter.md) |
| `rviz` | `true` | Start [`rviz.launch.py`](rviz.md) |

The parts' own arguments (`cloud_topic`, `scan_topic`, `config`,
`rviz_config`) are visible to the included files too, so they can be set on
the main launch (`ros2 launch mobrob_mapping main.launch.py --show-args`).

A new part (the mapper, 0001) is one more entry in the `PARTS` map at the top
of the file: launch file name → on/off argument.

## Checks (2026-12-09)

- Default: nodes `/scan_converter` and `/rviz_mapping` start;
  `use_sim_time` is `True` on the converter; `/scan` has 1 publisher and
  1 subscriber (RViz).
- `rviz:=false`: only `/scan_converter` starts.

#!/bin/bash
OUT="E:/PCB/ESP32C5-uart/boards/wifi-uart/libs/wifi-uart.kicad_sym"
run() {
  id=$1; mode=$2
  for i in 1 2 3 4 5; do
    echo "=== $id attempt $i ($mode) ==="
    if python -m easyeda2kicad --lcsc_id "$id" $mode --symbol --footprint --output "$OUT" --project-relative --overwrite 2>&1 | grep -q "Created Kicad footprint"; then
      echo "OK $id"; return 0
    fi
    sleep 3
  done
  echo "FAIL $id"; return 1
}
run C9900026750 ""
run C41380227 ""
run C56379563 ""
run C2984264 ""
run C722761 ""
run C25804 "--footprint"
run C14663 "--footprint"
run C15850 "--footprint"
run C2879693 "--footprint"
echo DONE

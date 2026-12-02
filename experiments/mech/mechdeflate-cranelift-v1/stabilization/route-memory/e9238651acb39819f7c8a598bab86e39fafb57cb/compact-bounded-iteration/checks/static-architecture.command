cargo +nightly-2026-03-03 fmt --all -- --check
python3 -B -m unittest \
  tests.ci.test_ci_impact \
  tests.ci.test_ci_full_contract \
  tests.ci.test_ci_test_inventory \
  scripts.tests.test_ci_impact_checkout \
  scripts.tests.test_native_macos_ci \
  tests.browser.harness.test_chrome_session \
  tests.browser.harness.test_completion_server
python3 scripts/check-production-resident-routing.py
python3 scripts/check-warning-policy.py
python3 scripts/check-interactive-architecture.py
python3 scripts/check-compiler-planning-quarantine.py
scripts/check-unsafe-boundaries.sh
python3 scripts/check-runtime-factory-safety.py
python3 scripts/check-value-execution-boundary.py
python3 scripts/check-value-system-contract.py
python3 scripts/check-no-retired-value-system.py
python3 scripts/check-type-memory-boundary.py
python3 scripts/check-type-system.py
python3 scripts/check-semantic-type-authority.py
python3 scripts/check-memory-planner.py
python3 scripts/check-memory-runtime.py
python3 scripts/check-bytecode-v1-format.py

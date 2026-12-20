# Moving selection after the range proofs still loses the read witness

Apply the [ordering change](changes.patch) to f8ee48d4e1 and the [same configuration](../layout25/root/config.patch) as the earlier refusal. The change moves the existing pure root choice pass after carry, range and flow proofs. The final verifier is unchanged. Use the ordinary two-level checked build. The [release compiler digest](compiler.sha256) and [complete output](emission.log.gz) identify this untimed experiment.

| Root pass | Choices folded | Unsigned proofs | Windows | Reads | Final verifier |
|---|---:|---:|---:|---:|---|
| Earlier | 348 | 987 | 286 | 712 | Refused |
| Later | 355 | 982 | 288 | 712 | Refused |

Both refusals identify the same load at marker 0xc04119ae in block440151. The earlier [diagnostic](../layout25/diagnostic) lost evidence for the current initialized length. The later ordering brought the counts back to the successful range control but did not restore the final read witness. No Level 6 object was accepted. This rules out changing just the relative order of these passes as a fix. The experimental compiler diff added 17 lines and removed 14. No runtime, Mech source or test code changed. No trial was timed or adopted.

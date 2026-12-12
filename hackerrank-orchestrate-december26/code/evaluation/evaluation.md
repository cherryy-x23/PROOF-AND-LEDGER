# PROOF & LEDGER — Evaluation Report

## Summary
- **Scored requests evaluated**: 500
- **Output rows present**: 500 (missing: 0)
- **PASS**: 190
- **PARTIAL**: 310
- **FAIL**: 0

## Sample Benchmark Check (`sample_marketing_requests.csv` vs `sample_output.csv`)
- **Sample cases checked**: 37
- **Sample budget reconciliation**: 37/37
- **Exact allocation set match vs worked sample**: 36/37
- **Single sample discrepancy (`case_12`)**: Defensible alternative allocation, not an engine error. Both plans allocate `$125` (`$0` unallocated) to `ad_53` across the same two eligible, constraint-passing scopes (`scope_101` Midwest cap `$75`, `scope_46` Northeast cap `$89`; `playset_return_rate` 6.25% and 5.88% `<= 13%`). Our engine ranked by total confirmed `net_value` (`$343` in `scope_46` vs `$329` in `scope_101`), yielding `scope_46=$89, scope_101=$36`; the worked sample ranked by `net_value` per dollar of observed spend (`$5.39` in `scope_101` vs `$4.70` in `scope_46`), yielding `scope_101=$75, scope_46=$50`.

## Known Limitations
- `PARTIAL` verdicts reflect cases with pending/unavailable metrics at `as_of`, `NULL` `remaining_capacity` in `ad_limits`, or unstated test deadline durations (`fits_deadline=null`).
- Deterministic local extraction does not extrapolate unstated reservation multipliers or qualitative deadline rules.

## Per-Case Verdicts

| case_id | Verdict | Notes |
| --- | --- | --- |
| case_36 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_37 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_38 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_41 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_43 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_44 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_46 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_47 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_48 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_49 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_50 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_52 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_54 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_55 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_57 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_58 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_59 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_60 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_61 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_62 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_63 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_64 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_65 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_67 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_68 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_70 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_71 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_72 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_73 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_74 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_75 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_76 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_77 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_78 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_80 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_81 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_82 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_83 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_85 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_86 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_87 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_88 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_89 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_90 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_91 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_93 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_94 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_99 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_100 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_101 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_102 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_103 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_106 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_107 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_109 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_111 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_112 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_113 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_114 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_115 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_116 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_117 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_118 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_119 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_121 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_122 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_123 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_124 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_126 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_127 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_128 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_129 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_131 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_132 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_133 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_134 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_135 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_138 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_139 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_140 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_141 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_142 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_143 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_145 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_147 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_148 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_149 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_150 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_151 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_152 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_153 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_155 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_156 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_157 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_158 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_160 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_161 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_162 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_164 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_165 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_166 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_168 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_169 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_170 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_171 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_172 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_173 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_175 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_176 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_177 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_178 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_179 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_180 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_182 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_183 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_184 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_188 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_189 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_190 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_191 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_192 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_193 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_195 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_196 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_197 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_198 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_199 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_200 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_201 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_202 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_205 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_207 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_208 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_209 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_210 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_211 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_212 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_213 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_214 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_215 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_216 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_217 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_218 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_219 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_221 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_222 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_224 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_225 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_226 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_227 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_228 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_229 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_231 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_232 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_233 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_234 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_235 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_236 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_237 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_238 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_240 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_241 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_242 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_243 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_244 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_245 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_246 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_247 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_249 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_250 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_251 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_253 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_254 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_255 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_256 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_257 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_258 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_260 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_261 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_263 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_264 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_265 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_266 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_267 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_268 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_270 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_272 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_273 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_274 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_275 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_276 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_277 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_281 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_282 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_283 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_285 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_287 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_288 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_289 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_290 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_291 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_293 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_294 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_295 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_296 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_297 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_298 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_299 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_300 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_302 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_303 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_304 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_305 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_306 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_307 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_308 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_309 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_311 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_312 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_313 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_314 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_315 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_316 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_317 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_318 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_319 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_320 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_322 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_323 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_325 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_326 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_327 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_328 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_329 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_330 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_331 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_332 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_333 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_334 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_335 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_336 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_337 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_339 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_340 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_342 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_343 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_346 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_347 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_348 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_349 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_350 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_351 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_352 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_353 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_354 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_355 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_358 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_359 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_360 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_361 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_362 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_364 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_365 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_366 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_367 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_370 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_371 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_372 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_374 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_375 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_376 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_377 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_378 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_379 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_380 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_382 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_383 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_384 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_385 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_386 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_387 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_388 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_389 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_390 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_391 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_392 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_393 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_394 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_395 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_396 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_397 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_398 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_399 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_400 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_401 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_402 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_404 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_406 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_407 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_408 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_409 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_411 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_412 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_413 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_414 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_415 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_416 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_417 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_418 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_419 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_421 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_422 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_423 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_424 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_425 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_426 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_427 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_429 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_430 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_431 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_432 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_433 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_434 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_435 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_436 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_437 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_438 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_440 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_441 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_442 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_443 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_444 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_446 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_447 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_448 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_449 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_450 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_451 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_452 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_453 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_454 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_455 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_456 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_457 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_458 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_459 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_460 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_461 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_462 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_463 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_464 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_465 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_466 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_467 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_468 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_469 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_470 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_471 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_472 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_473 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_474 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_477 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_479 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_480 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_481 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_482 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_483 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_484 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_485 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_486 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_487 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_488 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_490 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_491 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_492 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_494 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_495 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_497 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_498 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_499 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_500 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_501 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_502 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_503 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_505 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_507 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_510 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_512 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_513 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_514 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_515 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_516 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_517 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_518 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_519 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_520 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_521 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_522 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_523 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_525 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_526 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_528 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_529 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_531 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_532 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_533 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_534 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_535 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_536 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_537 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_538 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_539 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_541 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_542 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_543 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_544 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_545 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_546 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_547 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_548 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_550 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_551 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_552 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_553 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_554 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_555 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_556 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_557 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_559 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_561 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_562 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_565 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_567 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_568 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_569 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_570 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_571 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_572 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_573 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_574 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_575 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_576 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_577 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_578 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_579 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_580 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_581 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_582 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_584 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_585 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_586 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_587 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_588 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_589 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_590 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_591 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_592 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_593 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_595 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_596 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_597 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_598 | PARTIAL | unknown remaining_capacity in ad_limits; test deadline feasibility unknown |
| case_599 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_600 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_601 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_602 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_603 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_604 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_605 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_606 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_607 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_608 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_609 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_610 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_611 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_612 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_613 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_614 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_617 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_618 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_619 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_620 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_621 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_622 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_624 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_625 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_626 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_627 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_628 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_629 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_631 | PARTIAL | unknown remaining_capacity in ad_limits |
| case_632 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_634 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_635 | PARTIAL | contains pending/unavailable metric at cutoff; unknown remaining_capacity in ad_limits |
| case_638 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_639 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_640 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_641 | PASS | All schema, budget, eligibility, cap, secondary, and evidence checks passed. |
| case_642 | PARTIAL | contains pending/unavailable metric at cutoff |
| case_643 | PARTIAL | contains pending/unavailable metric at cutoff |

# Blood compared with Mech AOT and Rust

Unranked Blood checks on battery power, one full process per program. References are retained medians on AC power.

| Workload | Blood program | App LOC | Blood (s) | Mech AOT (s) | × Mech AOT | Rust (s) | × Rust |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| N-body | Speed-oriented | 102 | 1.145769 | 1.039486 | 1.102× | 1.087958 | 1.053× |
| N-body | Compact | 81 | 1.591924 | 1.039486 | 1.531× | 1.087958 | 1.463× |
| N-body | Authors’ version | 174 | 1.282851 | 1.039486 | 1.234× | 1.087958 | 1.179× |
| Mandelbrot | Speed-oriented | 60 | 0.257194 | 0.442217 | 0.582× | 0.422513 | 0.609× |
| Mandelbrot | Compact | 31 | 11.590252 | 0.442217 | 26.209× | 0.422513 | 27.432× |
| Mandelbrot | Authors’ version | 77 | 10.180450 | 0.442217 | 23.021× | 0.422513 | 24.095× |
| K-nucleotide | Speed-oriented | 127 | 0.741789 | 0.513828 | 1.444× | 0.554751 | 1.337× |
| K-nucleotide | Compact | 53 | 6.215121 | 0.513828 | 12.096× | 0.554751 | 11.203× |
| Spectral norm | Speed-oriented | 69 | 0.061389 | 0.086075 | 0.713× | 0.086372 | 0.711× |
| Spectral norm | Compact | 43 | 0.770872 | 0.086075 | 8.956× | 0.086372 | 8.925× |
| Spectral norm | Authors’ version | 85 | 0.764265 | 0.086075 | 8.879× | 0.086372 | 8.849× |
| Reverse complement | Speed-oriented | 108 | 0.630465 | 0.122859 | 5.132× | 0.113977 | 5.531× |
| Reverse complement | Compact | 54 | 0.446960 | 0.122859 | 3.638× | 0.113977 | 3.921× |
| Fannkuch-redux | Speed-oriented | 146 | 1.774444 | 1.702457 | 1.042× | 1.742619 | 1.018× |
| Fannkuch-redux | Compact | 42 | 21.374243 | 1.702457 | 12.555× | 1.742619 | 12.266× |
| Fannkuch-redux | Authors’ version | 107 | 21.205559 | 1.702457 | 12.456× | 1.742619 | 12.169× |
| FASTA | Speed-oriented | 174 | 0.866198 | 0.541193 | 1.601× | 0.563287 | 1.538× |
| FASTA | Compact | 41 | 2.451476 | 0.541193 | 4.530× | 0.563287 | 4.352× |
| Binary trees | Speed-oriented | 85 | 0.215205 | 0.394411 | 0.546× | 0.361015 | 0.596× |
| Binary trees | Compact | 39 | 14.071132 | 0.394411 | 35.676× | 0.361015 | 38.977× |
| Binary trees | Authors’ version | 94 | 9.390358 | 0.394411 | 23.809× | 0.361015 | 26.011× |
| Regex-redux | Speed-oriented | 67 | 0.240571 | 0.489612 | 0.491× | 0.469501 | 0.512× |
| Regex-redux | Compact | 37 | 0.520135 | 0.489612 | 1.062× | 0.469501 | 1.108× |
| Pi digits | Speed-oriented | 64 | 0.374351 | 0.290062 | 1.291× | 0.303086 | 1.235× |
| Pi digits | Compact | 37 | 1.158004 | 0.290062 | 3.992× | 0.303086 | 3.821× |

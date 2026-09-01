# English terminology

This glossary establishes consistent usage in *Mathematical Computing and
Reproducible Experiments*. It aligns with the Indonesian course's conceptual
distinctions while providing natural English prose. Package names, APIs,
identifiers, command-line flags, and machine-readable fields remain literal
when translating them would change the interface a learner must use.

| Term | Meaning and editorial use |
|---|---|
| algorithm | A specified procedure; distinguish the procedure from one implementation. |
| analysis | Examination of a mathematical problem, algorithm, or result; specify which. |
| numerical method | A procedure for obtaining numerical results, often approximations. |
| computation / computational | The general activity or property; use *calculation* for a particular arithmetic operation where appropriate. |
| library | Reusable software; retain exact package and module names. |
| file | A stored object addressed through the filesystem; preserve literal paths. |
| input / output | What a computation receives or produces; do not silently rename code parameters. |
| exact computation | Computation with representations and operations exact for the stated objects, such as integer or rational arithmetic. |
| floating-point | A finite numerical representation; use the hyphen consistently. It is not synonymous with an arbitrary real number. |
| error | A quantified discrepancy relative to a reference; distinguish numerical error from an implementation mistake. |
| forward error | Discrepancy between the computed result and the intended exact result. |
| backward error | The perturbation of the original input for which the computed result can be interpreted as exact. |
| relative error | Error measured relative to a stated reference magnitude; address the zero-reference case explicitly. |
| conditioning | Sensitivity of a problem's answer to changes in its input; not algorithmic stability. |
| algorithmic stability | Behavior of an algorithm and its implementation in the presence of errors such as rounding. |
| time step | The increment used in a time discretization or numerical integration. |
| sequential / parallel computation | Execution in sequence or with overlapping work; state the relevant model and resources. |
| average | Specify the type of mean when it is not the ordinary arithmetic mean. |
| scalability | How behavior changes as problem size or resources change; name what is scaled. |
| reproducible experiment | An experiment with sufficient code, data, environment, protocol, and records to repeat and inspect its result; reproducibility must be supported, not assumed. |
| provenance | The recorded origin and transformation history of data, code, and artifacts. |
| manifest | An explicit inventory of artifacts, usually including paths, byte counts, and hashes. |
| receipt | A machine-readable record of checks actually performed, their inputs, and their results; not a promise of future checks. |
| computational evidence | A bounded observation from a computation that may support or challenge a claim. |
| mathematical proof | A valid argument establishing a mathematical claim under stated assumptions; output alone is not automatically a proof. |
| validation | Checking whether a result or model meets a stated purpose and assumptions. |
| verification | Checking specified properties or agreement with a defined implementation or contract; state exactly what was checked. |
| hidden notebook state | Values or effects retained by a kernel that are not reproduced by running the visible cells from a clean start in order. |

The Indonesian terminology audit used an Indonesian-language TeX source as a
field-usage witness. That source informed Indonesian word choices; it is not a
donor of English prose, code, figures, or exercises. The English edition
preserves the underlying mathematical distinctions rather than mechanically
retaining Indonesian word order.

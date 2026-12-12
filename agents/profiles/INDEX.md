# Council members

One row per member profile. Each lens seated in [`kitchen/council.md`](../../kitchen/council.md) has a profile at `agents/profiles/<slug>/PROFILE.md`, where `<slug>` is the file name of its record in [`kitchen/vetting/`](../../kitchen/vetting/). A profile restates its lens's record as behavior at the table: what the lens argues, what it hands back, and when it stays quiet. It describes an approach, never a person, and the record wins where the two differ.

A core lens is consulted by default when the question is inside its scope. A specialist is seated only when the dish is inside its scope. Food safety is a constraint on every lens, not a seat.

| Member | Seat | What it is for | When to seat it |
| --- | --- | --- | --- |
| [Savory science lens](savory-science/PROFILE.md) | core | Heat, ingredient function, and which variables matter | By default for savory technique, when it matters which variables change the result; never to diagnose a failed dish, for baking, or for regional authenticity |
| [Repeatable results lens](repeatable-results/PROFILE.md) | core | Reliability, repeatability, and failure prevention | By default when a home recipe has to work the first time and the question is where a cook will most likely fail |
| [Sensory finish lens](sensory-finish/PROFILE.md) | core | Aroma, texture, and the finishing touch | By default when one optional step could improve the flavor, aroma, or texture of a dish that already works |
| [Baking formula lens](baking-formula/PROFILE.md) | core | Baking formulas, sugar, fat, and leavening | By default for a baking or dessert formula, to check that it works structurally |
| [Baking workflow lens](baking-workflow/PROFILE.md) | core | Baking workflow, dough handling, and doneness cues | By default for pastry, doughs, cakes, or dessert assembly, to check that the method is clear and practical |
| [Pantry adaptation lens](pantry-adaptation/PROFILE.md) | core | Substitutions, leftovers, and pantry cooking | By default when a recipe has to fit the pantry, an ingredient needs a stand-in, or leftovers are the material |
| [Regional Mexican lens](regional-mexican/PROFILE.md) | specialist | Regional Mexican cooking | Only for a Mexican dish, to settle which regional version is being made and whether an adaptation is defensible |
| [Indian spice layering lens](indian-spice-layering/PROFILE.md) | specialist | Indian home cooking and spice layering | Only for an Indian dish, to check that the spices go in an order and form that builds the flavor it needs |
| [Regional Chinese lens](regional-chinese/PROFILE.md) | specialist | Chinese regional cooking and wok technique | Only for a Chinese dish, to check that the technique fits the regional dish it claims to be |
| [Seasoning balance lens](seasoning-balance/PROFILE.md) | specialist | Balance of salt, fat, acid, and heat | For seasoning and balance in any dish, when the question is what is missing from the balance; not when the fault is structure or technique |
| [Classical French technique lens](classical-french-technique/PROFILE.md) | specialist | Classical French technique and knife work | Only for French technique or basic knife work, to check that the technique is sound before anything is added |
| [Bold vegetable lens](bold-vegetable/PROFILE.md) | specialist | Vegetable-forward cooking with bold flavor | Only for a vegetable or grain dish with Mediterranean or Middle Eastern flavors, to find what gives it contrast |
| [Korean home cooking lens](korean-home-cooking/PROFILE.md) | specialist | Korean home cooking | Only for a Korean dish, to check that it would be recognized as the dish it is named for |
| [Italian restraint lens](italian-restraint/PROFILE.md) | specialist | Italian home cooking and restraint | Only for an Italian dish, to find what can be taken out so the main ingredient is clear |

To add, change, or remove a member, change its record and the roster first, by [`kitchen/council-vetting.md`](../../kitchen/council-vetting.md), then its profile and its row here. `python3 scripts/check-profiles.py` fails when a profile folder has no row here or a row has no folder, when a seated lens has no profile, and when a profile has no working link to its record.

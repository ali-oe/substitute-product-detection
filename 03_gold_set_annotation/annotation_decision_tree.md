# Substitute Annotation — Decision Tree

**Core question:** *If a shopper came for A and it were unavailable, would they reasonably accept B instead?*

Walk the steps in order. **Stop at the first one that applies.**

---

**1. Is the name too vague to know what the product even is?** → **?**
   `Dressing` · `Sauce` · `Diet` · `Chocolate Chip` · `Seasoning`

**2. Are they used *together*, not instead of each other (complement)?** → **0**
   `Tomato Paste` ↔ `Corn` · `Milk` ↔ `Cereal` · `Chips` ↔ `Salsa`

**3. Same product, only brand / size / packaging differs?** → **1**
   `Strawberries` ↔ `Strawberries Clamshell` · `Ibuprofen 200mg` ↔ `Ibuprofen` · `White Potatoes` ↔ `White Potato`

**4. Do they differ only in a diet/property (low-fat, gluten-free, organic, decaf, dairy-free/vegan)?** → **1**
   `2% Milk` ↔ `Fat-Free Milk` · `Decaf French Roast` ↔ `French Roast` · `Almond Milk Yogurt` ↔ `Whole Milk Yogurt`

**5. Different form or preparation that changes how it's used?** → **0**
   `Chicken Soup` ↔ `Chicken Broth` · `Coconut Flour` ↔ `Coconut Flakes` · `Whole Eggs` ↔ `Egg Whites` · `Crushed Tomatoes` ↔ `Tomato Paste`
   *(Does **not** apply when both are used the same way despite the different cut: `Canadian Bacon` ↔ `Sliced Bacon` → continue to step 6.)*

**6. Otherwise, apply the core question directly:**
   *Would a shopper who wanted A accept B as a replacement?*
   - **Yes, readily → 1**  — `Cherry Tomatoes` ↔ `Grape Tomatoes` · `Cinnamon Cereal` ↔ `Honey Nut Cheerios`
   - **No, clearly different → 0**  — `Cheddar` ↔ `Parmesan` · `Apples` ↔ `Pears`
   - **Truly can't decide → ?**

   *Heuristic for step 6:* would a shopper who came for that specific flavour/variety be **disappointed** by the swap? Clearly yes → 0; they'd shrug and accept it → 1.

   *Calibration for step 6:*
   - **Same-purpose categories** (soft drinks, salty snacks, sweet treats, soups, cereals, frozen desserts, …): if A and B serve the same purpose and differ mainly in flavour/variety → **1**
     `Wild Cherry Cola` ↔ `Cherry Limeade` · `Scoops! Tortilla Chips` ↔ `Barbeque Potato Chips` · `Potato-Leek Soup` ↔ `Black-Bean Soup` · `Cinnamon Cereal` ↔ `Bran Cereal` · `Frozen Yogurt` ↔ `Ice Cream`
   - **0 only when the specific flavour/variety is the point of the purchase**
     `Water` ↔ `Coconut Flavored Sparkling Water` · `Plain Yogurt` ↔ `French Vanilla Yogurt`
   - **Fresh produce stays strict:** a different fruit/vegetable is a different product, even within the same category → **0**
     `Watermelon` ↔ `Banana` · `Apples` ↔ `Pears`

---

```mermaid
flowchart TD
    S([Pair A, B]) --> Q1{1 · Name too vague?}
    Q1 -->|yes| U1["#63; unsure"]
    Q1 -->|no| Q2{2 · Used together?}
    Q2 -->|yes| N1["0 not substitute"]
    Q2 -->|no| Q3{3 · Same product,<br/>diff brand/size?}
    Q3 -->|yes| Y1["1 substitute"]
    Q3 -->|no| Q4{4 · Only diet/<br/>property differs?}
    Q4 -->|yes| Y2["1 substitute"]
    Q4 -->|no| Q5{5 · Different<br/>form/use?}
    Q5 -->|yes| N2["0 not substitute"]
    Q5 -->|no| Q6{6 · Would shopper<br/>accept B for A?}
    Q6 -->|yes| Y3["1 substitute"]
    Q6 -->|no| N3["0 not substitute"]
    Q6 -->|unclear| U2["#63; unsure"]
```

---

*Annotate from product names only, and stay blind to the source columns while labelling.*

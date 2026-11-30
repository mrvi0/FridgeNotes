-- Fridge Notes — pool of sticky-note bodies (localization keys).

require "FN/Config"

FN = FN or {}
FN.Texts = FN.Texts or {}

-- Keep keys ASCII. Bodies live in Translate/*/UI_*.txt as UI_FN_Body_NN.
FN.Texts.KEYS = {
    "UI_FN_Body_01",
    "UI_FN_Body_02",
    "UI_FN_Body_03",
    "UI_FN_Body_04",
    "UI_FN_Body_05",
    "UI_FN_Body_06",
    "UI_FN_Body_07",
    "UI_FN_Body_08",
    "UI_FN_Body_09",
    "UI_FN_Body_10",
    "UI_FN_Body_11",
    "UI_FN_Body_12",
    "UI_FN_Body_13",
    "UI_FN_Body_14",
    "UI_FN_Body_15",
    "UI_FN_Body_16",
    "UI_FN_Body_17",
    "UI_FN_Body_18",
    "UI_FN_Body_19",
    "UI_FN_Body_20",
}

function FN.Texts.count()
    return #FN.Texts.KEYS
end

function FN.Texts.keyAt(index)
    local n = FN.Texts.count()
    if n < 1 then
        return "UI_FN_Body_01"
    end
    local i = tonumber(index) or 1
    if i < 1 then
        i = 1
    end
    if i > n then
        i = ((i - 1) % n) + 1
    end
    return FN.Texts.KEYS[i]
end

function FN.Texts.pickIndex(rng)
    local n = FN.Texts.count()
    if n < 1 then
        return 1
    end
    if rng and rng.nextInt then
        return (rng:nextInt(n)) + 1
    end
    return ZombRand(n) + 1
end

function FN.Texts.bodyFor(index)
    local key = FN.Texts.keyAt(index)
    local text = getText(key)
    if text == key then
        return getText("UI_FN_Body_Fallback")
    end
    return text
end

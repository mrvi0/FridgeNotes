-- Fridge Notes — pool of sticky-note bodies (localization keys).

require "FN/Config"

FN = FN or {}
FN.Texts = FN.Texts or {}

local function keyFor(i)
    if i < 10 then
        return "UI_FN_Body_00" .. tostring(i)
    end
    if i < 100 then
        return "UI_FN_Body_0" .. tostring(i)
    end
    return "UI_FN_Body_" .. tostring(i)
end

FN.Texts.KEYS = {}
for i = 1, FN.NOTE_COUNT do
    FN.Texts.KEYS[i] = keyFor(i)
end

function FN.Texts.count()
    return #FN.Texts.KEYS
end

function FN.Texts.keyAt(index)
    local n = FN.Texts.count()
    if n < 1 then
        return "UI_FN_Body_001"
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

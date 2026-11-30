-- Fridge Notes — inject sticky notes into fridge procedural loot.

require "Items/ProceduralDistributions"
require "FN/Config"

FN = FN or {}

local FRIDGE_KEYS = {
    "FridgeGeneric",
    "FridgeOther",
    "FridgeOffice",
    "FridgeBreakRoom",
    "FridgeTrailerPark",
    "FridgeRich",
    "FridgeGarage",
    "FridgeSnacks",
    "FridgeHoarder",
    "FridgeFarmStorage",
}

local function spawnWeight()
    local sv = SandboxVars and SandboxVars.FridgeNotes
    local w = (sv and sv.SpawnWeight) or FN.DEFAULT_WEIGHT
    w = tonumber(w) or FN.DEFAULT_WEIGHT
    if w < 0 then
        w = 0
    end
    return w
end

local function inject(listName)
    local dist = ProceduralDistributions.list[listName]
    if type(dist) ~= "table" or type(dist.items) ~= "table" then
        return false
    end
    local items = dist.items
    for i = 1, #items, 2 do
        if items[i] == FN.ITEM_TYPE then
            items[i + 1] = spawnWeight()
            return true
        end
    end
    table.insert(items, FN.ITEM_TYPE)
    table.insert(items, spawnWeight())
    return true
end

local n = 0
for _, key in ipairs(FRIDGE_KEYS) do
    if inject(key) then
        n = n + 1
    end
end

print("[FridgeNotes] fridge loot lists patched: " .. tostring(n) .. " | weight " .. tostring(spawnWeight()))

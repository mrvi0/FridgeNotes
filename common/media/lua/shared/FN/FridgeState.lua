-- Fridge Notes — sticky-note state on world fridge IsoObjects (ModData FN).
-- Presence + text index are deterministic from square coords so SP/MP agree.

require "FN/Config"
require "FN/Texts"

FN = FN or {}
FN.FridgeState = FN.FridgeState or {}

local FRIDGE_TYPES = {
    fridge = true,
    freezer = true,
}

local function chancePercent()
    local sv = SandboxVars and SandboxVars.FridgeNotes
    local c = (sv and sv.ChancePercent) or FN.DEFAULT_CHANCE
    c = tonumber(c) or FN.DEFAULT_CHANCE
    if c < 0 then
        c = 0
    end
    if c > 100 then
        c = 100
    end
    return c
end

local function squareXYZ(obj)
    if not obj or not obj.getSquare then
        return nil, nil, nil
    end
    local sq = obj:getSquare()
    if not sq then
        return nil, nil, nil
    end
    return sq:getX(), sq:getY(), sq:getZ()
end

-- Stable positive hash for coords (ASCII-only, Kahlua-safe).
local function coordHash(x, y, z, salt)
    local h = (x * 73856093) + (y * 19349663) + (z * 83492791) + (salt or 0)
    if h < 0 then
        h = -h
    end
    return h
end

function FN.FridgeState.isFridgeType(typeName)
    return typeName ~= nil and FRIDGE_TYPES[typeName] == true
end

function FN.FridgeState.objectHasFridge(obj)
    if not obj then
        return false
    end
    if obj.getContainerCount and obj.getContainerByIndex then
        local n = obj:getContainerCount()
        if n and n > 0 then
            for i = 0, n - 1 do
                local c = obj:getContainerByIndex(i)
                if c and c.getType and FN.FridgeState.isFridgeType(c:getType()) then
                    return true
                end
            end
        end
    end
    if obj.getContainer then
        local c = obj:getContainer()
        if c and c.getType and FN.FridgeState.isFridgeType(c:getType()) then
            return true
        end
    end
    return false
end

function FN.FridgeState.findFridge(worldobjects)
    if not worldobjects then
        return nil
    end
    for i = 1, #worldobjects do
        local obj = worldobjects[i]
        if FN.FridgeState.objectHasFridge(obj) then
            return obj
        end
    end
    return nil
end

local function bag(obj)
    if not obj or not obj.getModData then
        return nil
    end
    local md = obj:getModData()
    local b = md[FN.MODDATA_KEY]
    if type(b) ~= "table" then
        b = {}
        md[FN.MODDATA_KEY] = b
    end
    return b
end

function FN.FridgeState.transmit(obj)
    if obj and obj.transmitModData then
        obj:transmitModData()
    end
end

local function computeRoll(obj)
    local x, y, z = squareXYZ(obj)
    if x == nil then
        return false, nil
    end
    local roll = coordHash(x, y, z, 17) % 100
    if roll >= chancePercent() then
        return false, nil
    end
    local n = FN.Texts.count()
    if n < 1 then
        return true, 1
    end
    local index = (coordHash(x, y, z, 91) % n) + 1
    return true, index
end

-- Ensure ModData exists. has/index are deterministic; taken persists.
function FN.FridgeState.ensure(obj)
    if not FN.FridgeState.objectHasFridge(obj) then
        return nil
    end
    local b = bag(obj)
    if not b then
        return nil
    end
    local has, index = computeRoll(obj)
    b.has = has
    if has then
        b.index = index
    else
        b.index = nil
    end
    if b.taken == nil then
        b.taken = false
    end
    return b
end

function FN.FridgeState.canRead(obj)
    local b = FN.FridgeState.ensure(obj)
    if not b then
        return false
    end
    return b.has == true and b.taken ~= true and b.index ~= nil
end

function FN.FridgeState.getIndex(obj)
    local b = FN.FridgeState.ensure(obj)
    if not b or not b.has or b.taken then
        return nil
    end
    return b.index
end

-- transmit=false: local-only (client optimistic hide before server confirms).
function FN.FridgeState.markTaken(obj, transmit)
    local b = bag(obj)
    if not b then
        return false
    end
    b.taken = true
    if transmit ~= false then
        FN.FridgeState.transmit(obj)
    end
    return true
end

function FN.FridgeState.findOnSquare(x, y, z)
    local cell = getCell()
    if not cell then
        return nil
    end
    local sq = cell:getGridSquare(x, y, z)
    if not sq then
        return nil
    end
    local objs = sq:getObjects()
    if not objs then
        return nil
    end
    for i = 0, objs:size() - 1 do
        local obj = objs:get(i)
        if FN.FridgeState.objectHasFridge(obj) then
            return obj
        end
    end
    return nil
end

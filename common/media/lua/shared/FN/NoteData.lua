-- Fridge Notes — attach / read ModData on note items.

require "FN/Config"
require "FN/Texts"

FN = FN or {}
FN.NoteData = FN.NoteData or {}

local function bag(item)
    if not item or not item.getModData then
        return nil
    end
    local md = item:getModData()
    local b = md[FN.MODDATA_KEY]
    if type(b) ~= "table" then
        b = {}
        md[FN.MODDATA_KEY] = b
    end
    return b
end

function FN.NoteData.isNote(item)
    if not item or not item.getFullType then
        return false
    end
    return item:getFullType() == FN.ITEM_TYPE
end

function FN.NoteData.setIndex(item, index)
    if not FN.NoteData.isNote(item) then
        return nil
    end
    local b = bag(item)
    if not b then
        return nil
    end
    local i = tonumber(index) or 1
    if i < 1 then
        i = 1
    end
    local n = FN.Texts.count()
    if n > 0 and i > n then
        i = ((i - 1) % n) + 1
    end
    b.index = i
    return b
end

function FN.NoteData.ensure(item)
    if not FN.NoteData.isNote(item) then
        return nil
    end
    local b = bag(item)
    if not b then
        return nil
    end
    if not b.index then
        if FN._pendingIndex then
            b.index = FN._pendingIndex
        else
            b.index = FN.Texts.pickIndex(nil)
        end
    end
    return b
end

function FN.NoteData.getBody(item)
    local b = FN.NoteData.ensure(item)
    if not b then
        return getText("UI_FN_Body_Fallback")
    end
    return FN.Texts.bodyFor(b.index)
end

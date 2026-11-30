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

function FN.NoteData.ensure(item)
    if not FN.NoteData.isNote(item) then
        return nil
    end
    local b = bag(item)
    if not b then
        return nil
    end
    if not b.index then
        b.index = FN.Texts.pickIndex(nil)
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

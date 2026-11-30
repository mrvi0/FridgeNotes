-- Fridge Notes — right-click Read on sticky notes.

require "ISUI/ISModalRichText"
require "FN/Config"
require "FN/NoteData"

FN = FN or {}
FN.ContextMenu = FN.ContextMenu or {}

function FN.ContextMenu.onRead(item, playerNum)
    if not item then
        return
    end
    local body = FN.NoteData.getBody(item)
    local title = getText("UI_FN_ReadTitle")
    local text = " <H1> " .. title .. " <LINE> <LINE> <RGB:1,1,1> " .. tostring(body) .. " <LINE> "
    local modal = ISModalRichText:new(0, 0, 420, 280, text, false, nil, nil, nil)
    modal:initialise()
    modal:addToUIManager()
end

local function firstNote(items)
    if not items then
        return nil
    end
    local ok, actual = pcall(ISInventoryPane.getActualItems, items)
    if not ok or not actual then
        return nil
    end
    for _, item in ipairs(actual) do
        if FN.NoteData.isNote(item) then
            return item
        end
    end
    return nil
end

local function readLabel()
    local label = getText("ContextMenu_FN_Read")
    if not label or label == "" or label == "ContextMenu_FN_Read" then
        return "Read fridge note"
    end
    return label
end

function FN.ContextMenu.onFill(playerNum, context, items)
    local note = firstNote(items)
    if not note then
        return
    end
    context:addOption(readLabel(), note, FN.ContextMenu.onRead, playerNum)
end

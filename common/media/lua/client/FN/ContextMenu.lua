-- Fridge Notes — world RMB on fridge + inventory Read.

require "ISUI/ISModalRichText"
require "FN/Config"
require "FN/NoteData"
require "FN/FridgeState"
require "FN/Texts"

FN = FN or {}
FN.ContextMenu = FN.ContextMenu or {}

local function label(key, fallback)
    local t = getText(key)
    if not t or t == "" or t == key then
        return fallback
    end
    return t
end

local function formatBody(body)
    local title = label("UI_FN_ReadTitle", "Fridge note")
    return " <H1> " .. title .. " <LINE> <LINE> <RGB:1,1,1> " .. tostring(body) .. " <LINE> "
end

local function giveNoteToPlayer(playerObj, index)
    if not playerObj or not index then
        return nil
    end
    FN._pendingIndex = index
    local item = playerObj:getInventory():AddItem(FN.ITEM_TYPE)
    FN._pendingIndex = nil
    if item then
        FN.NoteData.setIndex(item, index)
    end
    return item
end

function FN.ContextMenu.takeFromFridge(obj, playerNum, index)
    local playerObj = getSpecificPlayer(playerNum)
    if not playerObj or not obj then
        return
    end
    local b = FN.FridgeState.ensure(obj)
    if not b or b.has ~= true or b.taken == true then
        return
    end
    local idx = index or b.index
    if not idx then
        return
    end

    if isClient() then
        local sq = obj:getSquare()
        if not sq then
            return
        end
        sendClientCommand(playerObj, FN.MOD_ID, "TakeNote", {
            x = sq:getX(),
            y = sq:getY(),
            z = sq:getZ(),
            index = idx,
        })
        -- Local only — server persists + transmits after giving the item.
        FN.FridgeState.markTaken(obj, false)
        return
    end

    giveNoteToPlayer(playerObj, idx)
    FN.FridgeState.markTaken(obj, true)
end

function FN.ContextMenu.onFridgeModal(target, button, playerNum, obj)
    if not button or button.internal ~= "YES" then
        return
    end
    local index = nil
    if obj then
        local b = FN.FridgeState.ensure(obj)
        if b then
            index = b.index
        end
    end
    FN.ContextMenu.takeFromFridge(obj, playerNum, index)
end

function FN.ContextMenu.onReadFridge(obj, playerNum)
    if not obj then
        return
    end
    local index = FN.FridgeState.getIndex(obj)
    if not index then
        return
    end
    local body = FN.Texts.bodyFor(index)
    local text = formatBody(body)
    local modal = ISModalRichText:new(0, 0, 460, 300, text, true, nil, FN.ContextMenu.onFridgeModal, playerNum, playerNum, obj)
    modal.yesText = "UI_FN_Take"
    modal.noText = "UI_FN_Close"
    modal:initialise()
    modal:addToUIManager()
end

function FN.ContextMenu.onReadItem(item, playerNum)
    if not item then
        return
    end
    local body = FN.NoteData.getBody(item)
    local text = formatBody(body)
    local modal = ISModalRichText:new(0, 0, 460, 300, text, false, nil, nil, playerNum)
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

function FN.ContextMenu.onFillInventory(playerNum, context, items)
    local note = firstNote(items)
    if not note then
        return
    end
    context:addOption(label("ContextMenu_FN_Read", "Read fridge note"), note, FN.ContextMenu.onReadItem, playerNum)
end

function FN.ContextMenu.onFillWorld(playerNum, context, worldobjects, test)
    if test then
        return
    end
    local obj = FN.FridgeState.findFridge(worldobjects)
    if not obj then
        return
    end
    if not FN.FridgeState.canRead(obj) then
        return
    end
    context:addOption(label("ContextMenu_FN_Read", "Read fridge note"), obj, FN.ContextMenu.onReadFridge, playerNum)
end

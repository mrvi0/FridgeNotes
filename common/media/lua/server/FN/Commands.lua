-- Fridge Notes — MP: take sticky note from fridge into inventory.

require "FN/Config"
require "FN/FridgeState"
require "FN/NoteData"

FN = FN or {}
FN.Commands = FN.Commands or {}

local function giveNote(playerObj, index)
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

function FN.Commands.onClientCommand(module, command, playerObj, args)
    if module ~= FN.MOD_ID then
        return
    end
    if command ~= "TakeNote" then
        return
    end
    if not playerObj or type(args) ~= "table" then
        return
    end
    local x = tonumber(args.x)
    local y = tonumber(args.y)
    local z = tonumber(args.z)
    local index = tonumber(args.index)
    if not x or not y or not z or not index then
        return
    end
    local obj = FN.FridgeState.findOnSquare(x, y, z)
    if not obj then
        return
    end
    local b = FN.FridgeState.ensure(obj)
    if not b or b.has ~= true or b.taken == true then
        return
    end
    local idx = b.index or index
    giveNote(playerObj, idx)
    FN.FridgeState.markTaken(obj)
end

if not FN.__serverCommandsBooted then
    FN.__serverCommandsBooted = true
    Events.OnClientCommand.Add(FN.Commands.onClientCommand)
    print("[FridgeNotes] server commands ready")
end

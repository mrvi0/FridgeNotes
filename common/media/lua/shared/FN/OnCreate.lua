-- Fridge Notes — OnCreate for loot-spawned notes (shared so script can resolve it).

require "FN/Config"
require "FN/NoteData"

FN = FN or {}

function FN.OnCreateFridgeNote(item)
    if not item then
        return
    end
    FN.NoteData.ensure(item)
end

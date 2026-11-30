-- Fridge Notes — OnCreate when a note item is created (sets text index).

require "FN/Config"
require "FN/NoteData"

FN = FN or {}

function FN.OnCreateFridgeNote(item)
    if not item then
        return
    end
    FN.NoteData.ensure(item)
end

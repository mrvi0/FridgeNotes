-- Fridge Notes — client hooks (idempotent).

require "FN/ContextMenu"

FN = FN or {}

if not FN.__clientBooted then
    FN.__clientBooted = true
    Events.OnFillInventoryObjectContextMenu.Add(FN.ContextMenu.onFillInventory)
    Events.OnFillWorldObjectContextMenu.Add(FN.ContextMenu.onFillWorld)
    print("[FridgeNotes] client hooks ready")
end

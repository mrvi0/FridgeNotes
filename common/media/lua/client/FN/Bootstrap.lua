-- Fridge Notes — client hooks (idempotent).

require "FN/ContextMenu"

FN = FN or {}

if not FN.__clientBooted then
    FN.__clientBooted = true
    Events.OnFillInventoryObjectContextMenu.Add(FN.ContextMenu.onFill)
    print("[FridgeNotes] client hooks ready")
end

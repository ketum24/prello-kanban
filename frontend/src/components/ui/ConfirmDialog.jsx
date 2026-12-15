import Modal from "./Modal";
import Button from "./Button";

function ConfirmDialog({
    title,
    message,
    confirmLabel = "Delete",
    cancelLabel = "Cancel",
    danger = true,
    pending = false,
    confirmDisabled = false,
    onConfirm,
    onClose,
    children,
}) {
    const handleClose = () => {
        if (!pending) onClose();
    };

    const handleConfirm = () => {
        if (!pending) onConfirm();
    };

    return (
        <Modal title={title} onClose={handleClose}>
            <div className="space-y-4">
                {message && <p className="text-sm text-gray-600">{message}</p>}
                {children}

                <div className="flex justify-end gap-2">
                    <Button variant="secondary" onClick={handleClose} disabled={pending}>
                        {cancelLabel}
                    </Button>
                    <Button
                        variant={danger ? "danger" : "primary"}
                        onClick={handleConfirm}
                        disabled={pending || confirmDisabled}
                    >
                        {pending ? "Working..." : confirmLabel}
                    </Button>
                </div>
            </div>
        </Modal>
    );
}

export default ConfirmDialog;

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import CreateGroupForm from "../components/Forms/CreateGroupForm";
import UserGroupTable from "../components/User/UserGroupTable";
import MyTaskList from "../components/User/MyTaskList";
import PageLayout from "../components/ui/PageLayout";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Input from "../components/ui/Input";
import Modal from "../components/ui/Modal";
import ConfirmDialog from "../components/ui/ConfirmDialog";
import { formatError } from "../lib/errors";

function DashBoard() {
    const [showCreateGroupForm, setShowCreateGroupForm] = useState(false);
    const [refreshKey, setRefreshKey] = useState(0);
    const [username, setUsername] = useState("");
    const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
    const [confirmUsername, setConfirmUsername] = useState("");
    const [deletingAccount, setDeletingAccount] = useState(false);
    const [deleteError, setDeleteError] = useState(null);
    const [profileError, setProfileError] = useState(null);
    const navigate = useNavigate();

    const handleGroupCreated = () => {
        setShowCreateGroupForm(false);
        setRefreshKey((prev) => prev + 1); /* to reset the table to fetch data again */
    };

    useEffect(() => {
        const fetchMe = async () => {
            const token = localStorage.getItem("accessToken");
            if (!token) return;
            try {
                const response = await fetch(`${import.meta.env.VITE_API_URL}/users/me`, {
                    method: "GET",
                    headers: {
                        "Authorization": `Bearer ${token}`,
                        "Content-Type": "application/json",
                    },
                });
                if (response.ok) {
                    const data = await response.json();
                    setUsername(data.username);
                } else {
                    setProfileError("Could not load your account details.");
                }
            } catch (err) {
                console.error("Error fetching current user:", err);
                setProfileError("Network error loading your account details.");
            }
        };

        fetchMe();
    }, []);

    const handleDeleteAccount = async () => {
        const token = localStorage.getItem("accessToken");
        setDeletingAccount(true);
        setDeleteError(null);
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/users/me`, {
                method: "DELETE",
                headers: {
                    "Authorization": `Bearer ${token}`,
                },
            });
            if (response.ok) {
                localStorage.clear();
                window.dispatchEvent(new Event("auth-changed"));
                navigate("/");
                return;
            }
            const errorData = await response.json().catch(() => null);
            setDeleteError(formatError(errorData?.detail, "Error deleting account"));
        } catch (err) {
            console.error("Error deleting account:", err);
            setDeleteError("Network error while deleting the account.");
        } finally {
            setDeletingAccount(false);
        }
    };

    return (
        <PageLayout>
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <h1 className="text-2xl font-semibold tracking-tight text-gray-900">Dashboard</h1>
                    <p className="mt-1 text-sm text-gray-500">
                        Here you can create new groups, view your group list and tasks assigned to you.
                    </p>
                </div>
                <Button onClick={() => setShowCreateGroupForm(true)}>Create new group</Button>
            </div>

            <div className="mt-8">
                <UserGroupTable key={refreshKey} />
            </div>

            <div className="mt-8">
                <MyTaskList />
            </div>

            {(username || profileError) && (
                <Card className="mt-8 border-red-200 p-5">
                    <h2 className="text-sm font-semibold text-red-700">Danger zone</h2>
                    <p className="mt-1 text-sm text-gray-500">
                        Deleting your account cannot be undone. Groups where you are the only member are
                        deleted; shared groups keep their data, with another admin taking over.
                    </p>
                    <Button
                        variant="danger"
                        className="mt-4"
                        disabled={!username}
                        onClick={() => {
                            setConfirmUsername("");
                            setDeleteError(null);
                            setShowDeleteConfirm(true);
                        }}
                    >
                        Delete account
                    </Button>
                    {profileError && (
                        <p className="mt-2 text-sm text-red-600">{profileError}</p>
                    )}
                </Card>
            )}

            {showCreateGroupForm && (
                <Modal title="Create a group" onClose={() => setShowCreateGroupForm(false)}>
                    <CreateGroupForm onSuccess={handleGroupCreated} />
                </Modal>
            )}

            {showDeleteConfirm && (
                <ConfirmDialog
                    title="Delete account"
                    message={`This permanently deletes your account and cannot be undone. Groups where you are the only member are deleted; shared groups keep their data and another admin takes over. Tasks assigned to you are unassigned and invites you created are revoked. Type your username to confirm.`}
                    confirmLabel="Delete account"
                    pending={deletingAccount}
                    confirmDisabled={confirmUsername !== username}
                    onConfirm={handleDeleteAccount}
                    onClose={() => setShowDeleteConfirm(false)}
                >
                    <label className="block text-sm font-medium text-gray-700">
                        Username
                        <Input
                            className="mt-1"
                            value={confirmUsername}
                            onChange={(event) => setConfirmUsername(event.target.value)}
                            placeholder={username}
                            autoComplete="off"
                        />
                    </label>
                    {deleteError && (
                        <p className="text-sm text-red-600">{deleteError}</p>
                    )}
                </ConfirmDialog>
            )}
        </PageLayout>
    );
}

export default DashBoard;

import { useEffect, useState, } from "react";
import { useNavigate, useParams } from 'react-router-dom';
import CreateBoardForm from "../components/Forms/CreateBoardForm";
import GroupBoardTable from "../components/Group/GroupBoardTable";
import GrpInvtLinkGenerator from "../components/Group/GrpInvtLinkGenerator";
import PageLayout from "../components/ui/PageLayout";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Modal from "../components/ui/Modal";
import ConfirmDialog from "../components/ui/ConfirmDialog";
import { formatError } from "../lib/errors";

function GroupDetail() {
    const { group_id } = useParams();
    const navigate = useNavigate();
    const [isAdmin, setIsAdmin] = useState(false);
    const [showCreateBoardForm, setShowCreateBoardForm] = useState(false);
    const [refreshKey, setRefreshKey] = useState(0);
    const [error, setError] = useState(null);
    const [groupName, setGroupName] = useState("");
    const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
    const [deletingGroup, setDeletingGroup] = useState(false);
    const [deleteError, setDeleteError] = useState(null);

    const handleBoardCreated = () => {
        setShowCreateBoardForm(false);
        setRefreshKey((prev) => prev + 1);
    }

    const handleDeleteGroup = async () => {
        const token = localStorage.getItem("accessToken");
        setDeletingGroup(true);
        setDeleteError(null);
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}`, {
                method: "DELETE",
                headers: {
                    "Authorization": `Bearer ${token}`,
                },
            });
            if (response.ok) {
                setShowDeleteConfirm(false);
                navigate("/dashboard");
                return;
            }
            const errorData = await response.json().catch(() => null);
            setDeleteError(formatError(errorData?.detail, "Error deleting group"));
        } catch (err) {
            console.error("Error deleting group:", err);
            setDeleteError("Network error while deleting the group.");
        } finally {
            setDeletingGroup(false);
        }
    }

    useEffect(() => {
        const fetchRole = async () => {
            /* FETCH MEMBER GROUP ROLE */ 
            try {
                const token = localStorage.getItem('accessToken');
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/members/me`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (response.ok) {
                    const data = await response.json();
                    if (data.role === "admin") {
                        setIsAdmin(true)
                    }
                    
                } else {
                    setError("Failed to fetch group role.");
                }
            } catch (err) {
                console.error("Error fetching role:", err);
                setError("Network error fetching role.");
            }
        };

        const fetchGroup = async () => {
            try {
                const token = localStorage.getItem('accessToken');
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (response.ok) {
                    const data = await response.json();
                    setGroupName(data.name);
                }
            } catch (err) {
                console.error("Error fetching group:", err);
            }
        };

        fetchRole();
        fetchGroup();
    }, [group_id]);

    return (
        <PageLayout>
            {/* TODO <button className="invite-user-btn">Invite</button>*/}
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <p className="text-xs font-medium uppercase tracking-wide text-blue-600">Group</p>
                    <h1 className="mt-1 text-2xl font-semibold tracking-tight text-gray-900">{groupName || `Group ${group_id}`}</h1>
                    {isAdmin && (
                        <span className="mt-2 inline-flex rounded-full bg-blue-50 px-2 py-1 text-xs font-medium text-blue-700">
                            You are an admin
                        </span>
                    )}
                </div>
                {isAdmin && (
                    <Button onClick={() => setShowCreateBoardForm(true)}>Create a board</Button>
                )}
            </div>

            {error && (
                <div className="mt-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>
            )}

            {isAdmin && (
                <Card className="mt-6 p-5">
                    <h2 className="text-sm font-semibold text-gray-900">Invite people</h2>
                    <p className="mt-1 text-sm text-gray-500">Share a link so others can join this group.</p>
                    <div className="mt-4">
                        <GrpInvtLinkGenerator />
                    </div>
                </Card>
            )}

            <div className="mt-8">
                <GroupBoardTable key={refreshKey} />
            </div>

            {isAdmin && (
                <Card className="mt-8 border-red-200 p-5">
                    <h2 className="text-sm font-semibold text-red-700">Danger zone</h2>
                    <p className="mt-1 text-sm text-gray-500">
                        Deleting this group permanently removes its boards, lists, tasks, invites and memberships.
                    </p>
                    <Button
                        variant="danger"
                        className="mt-4"
                        onClick={() => {
                            setDeleteError(null);
                            setShowDeleteConfirm(true);
                        }}
                    >
                        Delete group
                    </Button>
                </Card>
            )}

            {showCreateBoardForm && (
                <Modal title="Create a board" onClose={() => setShowCreateBoardForm(false)}>
                    <CreateBoardForm onSuccess={handleBoardCreated} />
                </Modal>
            )}

            {showDeleteConfirm && (
                <ConfirmDialog
                    title="Delete group"
                    message={`Delete "${groupName || `Group ${group_id}`}"? Its boards, lists, tasks, invites and memberships are deleted too. This cannot be undone.`}
                    pending={deletingGroup}
                    onConfirm={handleDeleteGroup}
                    onClose={() => setShowDeleteConfirm(false)}
                >
                    {deleteError && (
                        <p className="text-sm text-red-600">{deleteError}</p>
                    )}
                </ConfirmDialog>
            )}
        </PageLayout>
    );
}


export default GroupDetail

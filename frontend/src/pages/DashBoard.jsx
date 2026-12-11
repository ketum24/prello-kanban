import { useState } from "react";
import CreateGroupForm from "../components/Forms/CreateGroupForm";
import UserGroupTable from "../components/User/UserGroupTable";
import PageLayout from "../components/ui/PageLayout";
import Button from "../components/ui/Button";
import Modal from "../components/ui/Modal";

function DashBoard() {
    const [showCreateGroupForm, setShowCreateGroupForm] = useState(false);
    const [refreshKey, setRefreshKey] = useState(0);

    const handleGroupCreated = () => {
        setShowCreateGroupForm(false);
        setRefreshKey((prev) => prev + 1); /* to reset the table to fetch data again */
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

            {showCreateGroupForm && (
                <Modal title="Create a group" onClose={() => setShowCreateGroupForm(false)}>
                    <CreateGroupForm onSuccess={handleGroupCreated} />
                </Modal>
            )}
        </PageLayout>
    );
}

export default DashBoard;

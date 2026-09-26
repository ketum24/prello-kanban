import { useState } from "react";
import CreateGroupForm from "../components/Forms/CreateGroupForm";
import UserGroupTable from "../components/User/UserGroupTable";

function DashBoard() {
    const [showCreateGroupForm, setShowCreateGroupForm] = useState(false);
    const [refreshKey, setRefreshKey] = useState(0);

    const handleGroupCreated = () => {
        setShowCreateGroupForm(false);
        setRefreshKey((prev) => prev + 1); /* to reset the table to fetch data again */
    };

    return (
        <div className="user-dashboard">
            <div className="dashboard-header">
                <h1>Dashboard</h1>
                <p>Here you can create new groups, view your group list and tasks assigned to you.</p>
                <button
                    className="show-create-group-btn"
                    onClick={() => setShowCreateGroupForm(true)}
                >
                    Create new group
                </button>
            </div>

            {showCreateGroupForm && (
                <div className="create-group-overlay" onClick={() => setShowCreateGroupForm(false)}>
                    <div className="create-group-form-content" onClick={(e) => e.stopPropagation()}>
                        <button className="close-btn" onClick={() => setShowCreateGroupForm(false)}>X</button>
                        <CreateGroupForm onSuccess={handleGroupCreated} />
                    </div>
                </div>
            )}
            
            <div className="dashboard-content">
                <UserGroupTable key={refreshKey} />
            </div>
        </div>
    );
}

export default DashBoard;
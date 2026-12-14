import TaskCard from "../components/Kanban/TaskCard";
import { DragDropProvider } from "@dnd-kit/react";
import {move} from "@dnd-kit/helpers";
import { useEffect, useRef, useState } from "react";
import ListColumn from "../components/Kanban/ListColumn";
import CreateListForm from "../components/Forms/CreateListForm"
import CreateTaskForm from "../components/Forms/CreateTaskForm"
import EditTaskForm from "../components/Forms/EditTaskForm"
import { useParams } from "react-router-dom";
import PageLayout from "../components/ui/PageLayout";
import Modal from "../components/ui/Modal";
import ConfirmDialog from "../components/ui/ConfirmDialog";
import MemberSidebar from "../components/Group/MemberSidebar";
import { formatError } from "../lib/errors";

// Task ids are namespaced ("task-5") because dnd-kit needs ids unique across
// lists AND tasks. Resolve which list currently owns a task id.
const findListIdForTask = (order, taskId) => {
    const key = Object.keys(order).find((listId) => order[listId]?.includes(taskId));
    return key == null ? null : Number(key);
};

const sameOrder = (a, b) =>
    a.length === b.length && a.every((id, index) => id === b[index]);

        // AUTHORIZE ON FRONTEND FIRST! SWAGGER UI DOESN'T PUT TOKEN TO LOCALSTORAGE.
        // front end test group id = 5
        // front end test board id = 6
        // adminn, password  these are the credentials
        // frontend list 1,2,3,4,5   ids: 1,2,3,4,5
        // fe task 1,2,3,4,5,6,7   ids: 

export default function Board() {

    // eslint-disable-next-line no-unused-vars -- kept as a prototype fixture, do not delete
    const lst_list = [
        {
            id: 0,
            title: "lst-1",
            tasks: [{id: 9386, title: 'Destroy Sentry', p: 0}, {id: 313, title: 'Capture Point', p: 1}, {id: 7844, title: 'Defuse c4', p: 2}],
            p:0
        },
        {
            id: 1,
            title: "lst-2",
            tasks: [{id: 312314, title: 'Zıbabül ıvjül', p:0 }, {id: 78899, title: 'Ferrari dükkanı soy', p: 1}],
            p: 2
        },
        {
            id: 2,
            title: "lst-3",
            tasks: [{id: 9938, title: 'Youtubea video at', p: 0}, {id: 55325, title: 'Uçan arabaya bin', p: 1}],
            p: 1
        },
    ] // mock list DO NOT DELETE!!!!!!

    const { group_id, board_id } = useParams();
    
    //const group_id = 5 // test
    //const board_id = 6 // test

    // UI 
    const [boardTitle, setBoardTitle] = useState(""); // self explanatory
    const [listOrder, setListOrder] = useState([]); // sorted list ids ---> for positioning
    const [listDatas, setListDatas] = useState({}); // all lists    
    const [taskOrder, setTaskOrder] = useState({}); // sorted task ids ---> for positioning
    const [taskDatas, setTaskDatas] = useState({}); // all tasks

    const [prevListOrder, setPrevListOrder] = useState([]);
    const [prevTaskOrder, setPrevTaskOrder] = useState([]);

    // latest order, readable synchronously when a drag ends
    const taskOrderRef = useRef(taskOrder);
    const listOrderRef = useRef(listOrder);

    // drag bookkeeping, captured on drag start and read on drag end
    const dragStartListRef = useRef(null);
    const dragStartTaskOrderRef = useRef(null);
    const dragStartListOrderRef = useRef(null);

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    // Forms UI
    const [showCreateListForm, setShowCreateListForm] = useState(false);
    const [showCreateTaskForm, setShowCreateTaskForm] = useState(false);
    const [createTaskTargetListId, setCreateTaskTargetListId] = useState(null);

    // Task edit modal and the current user's role (viewers cannot delete).
    const [selectedTaskId, setSelectedTaskId] = useState(null);
    const [currentUserRole, setCurrentUserRole] = useState(null);

    // List deletion (admins only).
    const [listToDelete, setListToDelete] = useState(null);
    const [deletingList, setDeletingList] = useState(false);
    

    // Insert the created list locally so it shows up without a refetch.
    const handleListCreated = (data) => {
        setShowCreateListForm(false);
        if (!data?.id) return;

        setListDatas((prev) => ({ ...prev, [data.id]: { ...data, tasks: data.tasks ?? [] } }));

        const nextTaskOrder = { ...taskOrderRef.current, [data.id]: [] };
        taskOrderRef.current = nextTaskOrder;
        setTaskOrder(nextTaskOrder);

        const nextListOrder = [...listOrderRef.current, data.id];
        listOrderRef.current = nextListOrder;
        setListOrder(nextListOrder);
    }

    // Insert the created task locally so it shows up without a refetch.
    const handleTaskCreated = (data) => {
        const listId = data?.list_id ?? createTaskTargetListId;
        setShowCreateTaskForm(false);
        setCreateTaskTargetListId(null);
        if (!data?.id || listId == null) return;

        const renderId = `task-${data.id}`;
        setTaskDatas((prev) => ({ ...prev, [renderId]: data }));

        const currentIds = taskOrderRef.current[listId] ?? [];
        const nextTaskOrder = { ...taskOrderRef.current, [listId]: [...currentIds, renderId] };
        taskOrderRef.current = nextTaskOrder;
        setTaskOrder(nextTaskOrder);
    }

    // Replace the edited task in place; PATCH no longer carries list_id, so the
    // task never moves unless the user drags it.
    const handleTaskUpdated = (data) => {
        if (!data?.id) return;

        const renderId = `task-${data.id}`;
        setTaskDatas((prev) => ({ ...prev, [renderId]: { ...prev[renderId], ...data } }));
        setSelectedTaskId(null);
    }

    // Remove the deleted task from both the data map and its list order.
    const handleTaskDeleted = (task) => {
        if (!task?.id) return;

        const renderId = `task-${task.id}`;
        setTaskDatas((prev) => {
            const next = { ...prev };
            delete next[renderId];
            return next;
        });

        const nextTaskOrder = Object.fromEntries(
            Object.entries(taskOrderRef.current).map(([listId, ids]) => [
                listId,
                ids.filter((itemId) => itemId !== renderId),
            ])
        );
        taskOrderRef.current = nextTaskOrder;
        setTaskOrder(nextTaskOrder);
        setSelectedTaskId(null);
    }

    // Remove a deleted list, its tasks and their order from local state.
    const handleListDeleted = (listId) => {
        const deletedTaskIds = taskOrderRef.current[listId] ?? [];

        setTaskDatas((prev) => {
            const next = { ...prev };
            deletedTaskIds.forEach((taskId) => delete next[taskId]);
            return next;
        });

        const nextTaskOrder = { ...taskOrderRef.current };
        delete nextTaskOrder[listId];
        taskOrderRef.current = nextTaskOrder;
        setTaskOrder(nextTaskOrder);

        const nextListOrder = listOrderRef.current.filter((id) => id !== listId);
        listOrderRef.current = nextListOrder;
        setListOrder(nextListOrder);

        setListDatas((prev) => {
            const next = { ...prev };
            delete next[listId];
            return next;
        });

        setListToDelete(null);
    };

    const handleDeleteList = async () => {
        if (listToDelete == null) return;

        const token = localStorage.getItem("accessToken");
        setDeletingList(true);
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/boards/${board_id}/lists/${listToDelete}`, {
                method: "DELETE",
                headers: {
                    "Authorization": `Bearer ${token}`,
                },
            });
            if (response.ok) {
                handleListDeleted(listToDelete);
                return;
            }
            const errorData = await response.json().catch(() => null);
            alert(formatError(errorData?.detail, "Error deleting list"));
        } catch (error) {
            console.error("Error:", error);
            alert("Network error while deleting the list.");
        } finally {
            setDeletingList(false);
        }
    };

    // handle drop, patch/put  actually in this case post request to reorder
    // and websocket read, update with css transform smoothly
    const handleDrop = async (newListOrder, newTaskOrder, listId, targetListId) => {
        try {
            const token = localStorage.getItem("accessToken");
            // send new list order to api 
            if (newListOrder) {
                const response = await fetch(`${import.meta.env.VITE_API_URL}/boards/${board_id}/lists/reorder`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({"board_id": board_id, "list_ids": newListOrder.map(Number)})
                });
                if (response.ok) {
                    setListOrder(newListOrder);
                    listOrderRef.current = newListOrder;
                } else {    
                    const backup = dragStartListOrderRef.current ?? prevListOrder;
                    setListOrder(backup);
                    listOrderRef.current = backup;
                    const errorData = await response.json().catch(() => null);
                    alert(formatError(errorData?.detail, "Error moving list"));               
                }
            }

            
            // send new task order to api
            if ( newTaskOrder && listId != null && targetListId != null ) {
                const targetTasks = (newTaskOrder[targetListId] || []).map((id) => Number(String(id).replace('task-', '')));
                const response2 = await fetch(`${import.meta.env.VITE_API_URL}/${group_id}/tasks/reorder`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        "list_id": Number(listId),
                        "target_list_id": Number(targetListId),
                        "task_ids": targetTasks
                    })
                });
                if (response2.ok) {    
                    setTaskOrder(newTaskOrder);
                    taskOrderRef.current = newTaskOrder;
                } else {
                    const backup = dragStartTaskOrderRef.current ?? prevTaskOrder;
                    setTaskOrder(backup);
                    taskOrderRef.current = backup;
                    const errorData = await response2.json().catch(() => null);
                    alert(formatError(errorData?.detail, "Error moving task"));               
                }     
            }


        } catch(err) {
            const listBackup = dragStartListOrderRef.current ?? prevListOrder;
            setListOrder(listBackup);
            listOrderRef.current = listBackup;
            const taskBackup = dragStartTaskOrderRef.current ?? prevTaskOrder;
            setTaskOrder(taskBackup);
            taskOrderRef.current = taskBackup;
            console.error("Network error", err);
        }

    }

    useEffect(() => {

        const initialListPositions = [];
        const allBoardLists = {}; //
        const initialTaskPositions = {}; // latest item(task) order
        const allBoardTasks = {}; // store task 

        const fetchKanban = async () => {
            try {
                const token = localStorage.getItem("accessToken");
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/boards/${board_id}`, {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });
                if (response.ok) {
                    const data = await response.json();
                    const sortedLists = [...data.lists].sort((a, b) => a.position - b.position)
                    const sortedListIds = sortedLists.map(list => {
                        allBoardLists[list.id] = list
                        return list.id
                    });
                    sortedListIds.forEach((id, index)=> {
                        initialListPositions[index] = id;
                    });
                    
                    data.lists.forEach(list => {
                        const sortedTasks = [...list.tasks].sort((a, b) => a.position - b.position);
                        const sortedTaskIds = sortedTasks.map(task => {
                            // dnd-kit needs ids unique across lists AND tasks.
                            // Task ids 1..N collide with list ids, so namespace them.
                            const renderId = `task-${task.id}`;
                            allBoardTasks[renderId] = task;
                            return renderId;
                        });
                        
                        initialTaskPositions[list.id] = sortedTaskIds;
                    });
                    setBoardTitle(data.title);
                    setListOrder(initialListPositions);
                    listOrderRef.current = initialListPositions;
                    setListDatas(allBoardLists);
                    setTaskOrder(initialTaskPositions);
                    taskOrderRef.current = initialTaskPositions;
                    setTaskDatas(allBoardTasks);
                    setLoading(false);
                } else {
                    setError("Failed to fetch kanban data.")
                }

            } catch (err) {
                console.error("network error", err);
                setError("Network error while fetching kanban data.")

            } finally {
                setLoading(false);
            }
        }
        // initial fetch
        fetchKanban();
    }, []);

    useEffect(() => {
        const fetchRole = async () => {
            try {
                const token = localStorage.getItem("accessToken");
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/members/me`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (response.ok) {
                    const data = await response.json();
                    setCurrentUserRole(data.role ?? null);
                }
            } catch (err) {
                console.error("Error fetching role:", err);
            }
        };

        fetchRole();
    }, [group_id]);

    const selectedTask = selectedTaskId ? taskDatas[selectedTaskId] : null;
    const selectedTaskListId = selectedTaskId ? findListIdForTask(taskOrder, selectedTaskId) : null;
    const canDeleteTasks = currentUserRole === "admin" || currentUserRole === "member";
    const canDeleteLists = currentUserRole === "admin";

 
    if (loading) {
        return (
            <PageLayout wide>
                <div className="text-sm text-gray-500">Loading board...</div>
            </PageLayout>
        );
    }

    if (error) {
        return (
            <PageLayout wide>
                <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>
            </PageLayout>
        );
    }

    return (

        <PageLayout wide>
            <div className="flex items-end justify-between gap-4">
                <div>
                    <p className="text-xs font-medium uppercase tracking-wide text-blue-600">Board</p>
                    <h1 className="mt-1 text-2xl font-semibold tracking-tight text-gray-900">{boardTitle}</h1>
                </div>
            </div>

            <DragDropProvider
                onDragStart={(event) => {
                    // Back up BOTH orders. Cancel/rollback restores both, and a
                    // backup of [] (only one was set before) used to wipe the board.
                    setPrevTaskOrder(taskOrderRef.current);
                    setPrevListOrder(listOrderRef.current);

                    // Refs are the authoritative backups: state may be stale if the
                    // drag ends before any onDragOver render happened.
                    dragStartTaskOrderRef.current = taskOrderRef.current;
                    dragStartListOrderRef.current = listOrderRef.current;

                    const source = event.operation?.source;
                    if (source?.type === 'item' || source?.data?.type === 'item') {
                        // source.group / initialGroup can already point at the
                        // destination, so resolve the origin from the current order.
                        dragStartListRef.current = findListIdForTask(taskOrderRef.current, source?.id);
                    }
                }}
                onDragOver={(event) => {
                    const source = event.operation?.source;
                    if (source?.type === 'item' || source?.data?.type === 'item') {
                        setTaskOrder((prevTasks) => {
                            const nextTasks = move(prevTasks, event);
                            taskOrderRef.current = nextTasks;
                            return nextTasks;
                        });
                    }
                    if (source?.type === 'column' || source?.data?.type === 'column') {
                        setListOrder((lists) => {
                            const nextLists = move(lists, event);
                            listOrderRef.current = nextLists;
                            return nextLists;
                        });
                    }
                }}
                onDragEnd={(event) => {
                    if (event.canceled) {
                        const taskBackup = dragStartTaskOrderRef.current ?? prevTaskOrder;
                        setTaskOrder(taskBackup);
                        taskOrderRef.current = taskBackup;
                        const listBackup = dragStartListOrderRef.current ?? prevListOrder;
                        setListOrder(listBackup);
                        listOrderRef.current = listBackup;
                        return;
                    }
                    const source = event.operation?.source;
                    if (!source) return;
                    if (source?.type === 'item' || source?.data?.type === 'item') {
                        const endListId = findListIdForTask(taskOrderRef.current, source.id);
                        const startListId = dragStartListRef.current;

                        // Dropped outside any list: restore instead of losing the card.
                        if (endListId == null || startListId == null) {
                            const backup = dragStartTaskOrderRef.current;
                            if (backup) {
                                taskOrderRef.current = backup;
                                setTaskOrder(backup);
                            }
                            return;
                        }

                        // Same list, unchanged order -> nothing to persist.
                        if (startListId === endListId) {
                            const before = dragStartTaskOrderRef.current?.[endListId] ?? [];
                            const after = taskOrderRef.current[endListId] ?? [];
                            if (sameOrder(before, after)) return;
                        }

                        handleDrop(null, taskOrderRef.current, startListId, endListId);
                    } else if (source?.type === 'column' || source?.data?.type === 'column') {
                        // Unchanged column order -> nothing to persist.
                        if (sameOrder(dragStartListOrderRef.current ?? [], listOrderRef.current)) return;
                        handleDrop(listOrderRef.current, null, null, null);
                    }
                }}
                >
                <div className="mt-6 flex items-start gap-6">
                    <div className="flex min-w-0 flex-1 items-start gap-4 overflow-x-auto pb-4">
                    {listOrder.map((listId, listIndex) => (
                        <ListColumn
                            key={listId}
                            id={listId}
                            index={listIndex}
                            title={listDatas[listId]?.title}
                            canDelete={canDeleteLists}
                            onDelete={() => setListToDelete(listId)}
                        >
                            {taskOrder[listId]?.map((taskId, taskIndex) => {
                            return  (
                                <TaskCard
                                    key={taskId}
                                    id={taskId}
                                    title={taskDatas[taskId]?.title}
                                    index={taskIndex}
                                    group={listId}
                                    dueDate={taskDatas[taskId]?.due_date}
                                    completed={Boolean(taskDatas[taskId]?.completed_at)}
                                    onClick={() => setSelectedTaskId(taskId)}
                                />
                            )})}
                            
                            <div className="flex justify-end pt-1">
                                <button
                                    className="flex h-9 w-full items-center justify-center rounded-lg border border-dashed border-gray-300 text-lg font-medium text-gray-400 transition-colors hover:border-blue-300 hover:text-blue-600"
                                    onClick={() => {
                                        setCreateTaskTargetListId( listId ?? null);
                                        setShowCreateTaskForm(true);
                                    }}
                                    aria-label="Add task"
                                >+
                                </button>   
                            </div>

                        </ListColumn>
                    ))}

                    <button
                        onClick={() => {
                            /* 
                            const newListId = `list-${Date.now()}`;
                            setTaskOrder({...taskOrder, [newListId]: []});
                            setListOrder([...listOrder, newListId]); 
                            */
                            setShowCreateListForm(true);

                        }}
                        className="flex h-24 w-72 shrink-0 flex-col items-center justify-center gap-1 rounded-xl border border-dashed border-gray-300 text-sm font-medium text-gray-500 transition-colors hover:border-blue-300 hover:text-blue-600"
                    >+ Add list</button>

                    </div>
                    <MemberSidebar groupId={group_id} />
                </div>
            </DragDropProvider>
            {showCreateListForm && (
                <Modal title="Create a list" onClose={() => setShowCreateListForm(false)}>
                    <CreateListForm onSuccess={handleListCreated} />
                </Modal>
            )}
            {showCreateTaskForm && (
                <Modal title="Create a task" onClose={() => setShowCreateTaskForm(false)}>
                    <CreateTaskForm onSuccess={handleTaskCreated} listId={createTaskTargetListId} groupId={group_id} />
                </Modal>
            )}
            {selectedTask && selectedTaskListId != null && (
                <Modal title="Edit task" onClose={() => setSelectedTaskId(null)}>
                    <EditTaskForm
                        task={selectedTask}
                        listId={selectedTaskListId}
                        groupId={group_id}
                        canDelete={canDeleteTasks}
                        onSuccess={handleTaskUpdated}
                        onDeleted={handleTaskDeleted}
                    />
                </Modal>
            )}
            {listToDelete != null && (
                <ConfirmDialog
                    title="Delete list"
                    message={`Delete "${listDatas[listToDelete]?.title}"? Every task in this list is deleted too. This cannot be undone.`}
                    pending={deletingList}
                    onConfirm={handleDeleteList}
                    onClose={() => setListToDelete(null)}
                />
            )}

        </PageLayout>
    )
    
}

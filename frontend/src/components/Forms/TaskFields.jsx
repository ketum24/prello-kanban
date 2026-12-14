import Input from "../ui/Input";
import useGroupMembers from "../../hooks/useGroupMembers";

function TaskFields({
    title,
    onTitleChange,
    description,
    onDescriptionChange,
    assignedToId,
    onAssignedToIdChange,
    dueDate,
    onDueDateChange,
    completed,
    onCompletedChange,
    groupId,
    idPrefix = "task",
}) {
    const { members, loading: membersLoading, error: membersError } = useGroupMembers(groupId);

    return (
        <div className="space-y-4">
            <div>
                <label htmlFor={`${idPrefix}-title`} className="mb-1 block text-sm font-medium text-gray-700">Title</label>
                <Input
                    id={`${idPrefix}-title`}
                    type="text"
                    placeholder="Enter task title"
                    value={title}
                    onChange={(e) => onTitleChange(e.target.value)}
                    minLength={5}
                    maxLength={50}
                    pattern="[A-Za-z0-9, ]+"
                    title="5-50 characters: letters, numbers, spaces and commas only"
                    required
                />
                <small className="mt-1 block text-xs text-gray-500">
                    5-50 characters. Letters, numbers, spaces and commas only.
                </small>
            </div>

            <div>
                <label htmlFor={`${idPrefix}-description`} className="mb-1 block text-sm font-medium text-gray-700">Description</label>
                <textarea
                    id={`${idPrefix}-description`}
                    className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder:text-gray-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                    placeholder="Enter task description"
                    value={description}
                    onChange={(e) => onDescriptionChange(e.target.value)}
                    minLength={5}
                    maxLength={250}
                    pattern="[A-Za-z0-9,.? ]+"
                    title="5-250 characters: letters, numbers, spaces and periods/question marks only"
                    rows={3}
                    required
                />
                <small className="mt-1 block text-xs text-gray-500">
                    5-250 characters. No apostrophes, hyphens or line breaks.
                </small>
            </div>

            <div>
                <label htmlFor={`${idPrefix}-assignee`} className="mb-1 block text-sm font-medium text-gray-700">Assignee</label>
                <select
                    id={`${idPrefix}-assignee`}
                    className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200 disabled:bg-gray-50 disabled:text-gray-400"
                    value={assignedToId}
                    onChange={(e) => onAssignedToIdChange(e.target.value)}
                    disabled={membersLoading}
                >
                    <option value="">Unassigned</option>
                    {members.map((member) => (
                        <option key={member.user_id} value={member.user_id}>
                            {member.username}
                        </option>
                    ))}
                </select>
                {membersError && (
                    <small className="mt-1 block text-xs text-red-600">{membersError}</small>
                )}
            </div>

            <div>
                <label htmlFor={`${idPrefix}-due-date`} className="mb-1 block text-sm font-medium text-gray-700">Due date</label>
                <Input
                    id={`${idPrefix}-due-date`}
                    type="date"
                    value={dueDate}
                    onChange={(e) => onDueDateChange(e.target.value)}
                />
            </div>

            {onCompletedChange && (
                <label htmlFor={`${idPrefix}-completed`} className="flex items-center gap-2 text-sm font-medium text-gray-700">
                    <input
                        id={`${idPrefix}-completed`}
                        type="checkbox"
                        className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-2 focus:ring-blue-200"
                        checked={Boolean(completed)}
                        onChange={(e) => onCompletedChange(e.target.checked)}
                    />
                    Completed
                </label>
            )}
        </div>
    );
}

export default TaskFields;

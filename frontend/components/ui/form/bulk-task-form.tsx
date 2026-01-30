import React, { useState } from 'react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';

interface BulkTaskFormProps {
  onSubmit: (data: any[]) => void;
  onCancel: () => void;
}

const BulkTaskForm: React.FC<BulkTaskFormProps> = ({ onSubmit, onCancel }) => {
  const [tasksText, setTasksText] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});

  const validate = () => {
    const newErrors: Record<string, string> = {};

    if (!tasksText.trim()) {
      newErrors.tasksText = 'At least one task is required';
    } else {
      const tasks = tasksText.split('\n').filter(task => task.trim() !== '');
      if (tasks.length === 0) {
        newErrors.tasksText = 'At least one task is required';
      } else if (tasks.length > 50) {
        newErrors.tasksText = 'You can only create up to 50 tasks at once';
      } else {
        // Check if any task title exceeds 100 characters
        const tooLongTask = tasks.find(task => task.trim().length > 100);
        if (tooLongTask) {
          newErrors.tasksText = 'Each task title must be 100 characters or less';
        }
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (!validate()) {
      return;
    }

    const tasks = tasksText
      .split('\n')
      .map(task => task.trim())
      .filter(task => task !== '');

    const tasksData = tasks.map(title => ({
      title,
      description: '',
      completed: false
    }));

    onSubmit(tasksData);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="tasks" className="block text-sm font-medium text-gray-300 mb-1">
          Tasks (one per line) *
        </label>
        <textarea
          id="tasks"
          value={tasksText}
          onChange={(e) => setTasksText(e.target.value)}
          placeholder="Enter one task per line&#10;Example:&#10;Buy groceries&#10;Complete project&#10;Call client"
          className={`
            w-full px-3 py-2 border rounded-md shadow-sm
            focus:outline-none focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500
            bg-gray-700 border-gray-600 text-white
            ${errors.tasksText ? 'border-red-500' : 'border-gray-600'}
          `}
          rows={8}
        />
        {errors.tasksText && (
          <p className="mt-1 text-sm text-red-500">{errors.tasksText}</p>
        )}
        <p className="mt-1 text-xs text-gray-500">
          Enter one task per line. Maximum 50 tasks.
        </p>
      </div>

      <div className="flex justify-end space-x-3 pt-4">
        <Button type="button" variant="secondary" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" variant="primary">
          Create Tasks
        </Button>
      </div>
    </form>
  );
};

export default BulkTaskForm;
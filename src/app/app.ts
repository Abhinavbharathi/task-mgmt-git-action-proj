
import { Component, signal } from '@angular/core';

interface Task {
  id: number;
  title: string;
  completed: boolean;
}

@Component({
  selector: 'app-root',
  standalone: true,
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {

  tasks = signal<Task[]>([
    { id: 1, title: 'Learn Angular', completed: true },
    { id: 2, title: 'Learn GitHub Actions', completed: false },
    { id: 3, title: 'Build CI/CD Pipeline', completed: false }
  ]);

  addTask(event: Event, title: string): void {
    event.preventDefault();

    const taskTitle = title.trim();

    if (!taskTitle) {
      return;
    }

    const newTask: Task = {
      id: Date.now(),
      title: taskTitle,
      completed: false
    };

    this.tasks.update(tasks => [...tasks, newTask]);
  }

  toggleTask(id: number): void {
    this.tasks.update(tasks =>
      tasks.map(task =>
        task.id === id
          ? { ...task, completed: !task.completed }
          : task
      )
    );
  }

  deleteTask(id: number): void {
    this.tasks.update(tasks =>
      tasks.filter(task => task.id !== id)
    );
  }

  get completedCount(): number {
    return this.tasks().filter(task => task.completed).length;
  }

  get pendingCount(): number {
    return this.tasks().filter(task => !task.completed).length;
  }
}

import { render, screen } from '@testing-library/react';
import ProfileList from './ProfileList';
import React from 'react';
import { BrowserRouter } from 'react-router-dom';
import { vi } from 'vitest';
import { Profile } from '../api';

vi.mock('../api', () => ({
  getProfiles: vi.fn().mockResolvedValue([]),
}));

describe('ProfileList', () => {
  it('başarıyla render edilir ve başlık görünür', async () => {
    render(
      <BrowserRouter>
        <ProfileList />
      </BrowserRouter>
    );
    expect(await screen.findByText(/Analiz Edilen Profiller/i)).toBeInTheDocument();
  });
}); 
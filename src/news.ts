import { getCollection, type CollectionEntry } from 'astro:content';

type Post = CollectionEntry<'news'>;

/** 2026-09-02-some-title -> /2026/09/02/some-title/, the address used by the former WordPress site. */
export const newsPath = (post: Post) => `/${post.id.replace(/^(\d{4})-(\d\d)-(\d\d)-/, '$1/$2/$3/')}/`;
export const showDate = (date: Date) => date.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
export const allNews = async () => (await getCollection('news')).sort((a, b) => b.id.localeCompare(a.id));

import raw from './basic_words.csv?raw'
import { dictionaryFromCSV } from './deck'

export const dictionary = dictionaryFromCSV(raw)

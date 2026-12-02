from typing import Literal, Any
from pydantic import BaseModel, Field, ConfigDict, field_validator
class Input(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True,extra='forbid')
class SetInput(Input):
    title:str=Field(min_length=1,max_length=255)
    description:str|None=Field(None,max_length=5000)
class WordInput(Input):
    word:str=Field(min_length=1,max_length=255)
    meaning_vi:str=Field(min_length=1,max_length=2000)
    part_of_speech:str|None=Field(None,max_length=50)
    ipa:str|None=Field(None,max_length=255)
    example:str|None=Field(None,max_length=2000)
    note:str|None=Field(None,max_length=2000)
    accepted_answers:list[str]=Field(default_factory=list,max_length=20)
    @field_validator('accepted_answers')
    @classmethod
    def alternatives(cls,v):
        if any(not x.strip() or len(x)>255 for x in v): raise ValueError('Invalid alternative answer')
        return [x.strip() for x in v]
class WordsInput(Input):
    items:list[WordInput]=Field(min_length=1,max_length=500)
class DraftWord(BaseModel):
    word:str|None=None
    meaning_vi:str|None=None
    part_of_speech:str|None=None
    ipa:str|None=None
    example:str|None=None
    note:str|None=None
    needs_review:bool=False
    review_reason:str|None=None
class ExtractionResult(BaseModel):
    vocabularies:list[DraftWord]=Field(max_length=300)
Direction=Literal['en_vi','vi_en']
Kind=Literal['multiple_choice_en_vi','multiple_choice_vi_en','written','true_false','matching','fill_blank']
class ProgressItem(Input):
    vocabulary_id:str
    status:Literal['known','unknown']
class ProgressInput(Input):
    direction:Direction
    items:list[ProgressItem]=Field(min_length=1,max_length=500)
class QuizConfig(Input):
    question_count:int=Field(10,ge=1,le=50)
    question_types:list[Kind]=Field(min_length=1,max_length=6)
    shuffle_questions:bool=True
class Submit(Input):
    answers:dict[str,Any]=Field(default_factory=dict,max_length=50)

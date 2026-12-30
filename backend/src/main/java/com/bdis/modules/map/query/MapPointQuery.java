package com.bdis.modules.map.query;

import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class MapPointQuery {

    private String keyword;

    private String district;

    private Long herbId;

    private Long speciesId;

    public Long getSpeciesId() {
        if (speciesId != null && herbId != null && !speciesId.equals(herbId)) {
            throw new com.bdis.common.exception.BusinessException("herbId and speciesId must match");
        }
        return speciesId == null ? herbId : speciesId;
    }

    private Long baseId;

    private Boolean includeDisabled = false;
}
